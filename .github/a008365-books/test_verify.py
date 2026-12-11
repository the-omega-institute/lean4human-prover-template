import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import verify


class ReviewedMergeTests(unittest.TestCase):
    def setUp(self):
        self.row = json.loads(Path(verify.__file__).with_name('candidates.json').read_text())[0]
        row = self.row
        self.sha = '1' * 40
        repo = {'id': row['repository_id'], 'full_name': row['repository']}
        self.pr = {
            'number': row['pr'], 'state': 'open', 'merge_commit_sha': self.sha,
            'base': {'ref': 'main', 'sha': row['base'], 'repo': dict(repo)},
            'head': {'sha': row['head'], 'repo': dict(repo)},
        }
        self.ref = self.sha
        self.details = [row['base'], row['head'], row['tree']]
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.review = Path(temp.name).resolve() / 'review'
        self.paper = self.review / str(row['repository_id']) / str(row['pr']) / 'paper'
        self.paper.mkdir(parents=True)
        self.environment = {
            'GITHUB_EVENT_NAME': 'pull_request', 'GITHUB_SHA': self.sha,
            'GITHUB_REPOSITORY': row['repository'], 'GITHUB_REPOSITORY_ID': str(row['repository_id']),
            'GITHUB_REF': f"refs/pull/{row['pr']}/merge",
        }
        selected = [dict(row, merge=self.sha)]
        (self.review / 'selected.json').write_text(json.dumps(selected))

    def command(self, *args, cwd=None):
        row = self.row
        if args[:2] == ('gh', 'api'):
            self.assertEqual(args, ('gh', 'api', f"repos/{row['repository']}/pulls/{row['pr']}"))
            return json.dumps(self.pr).encode()
        self.assertEqual(cwd, self.paper)
        if args[:2] == ('git', 'fetch'):
            self.assertEqual(args[2:7], (
                '--quiet', '--no-tags', '--no-recurse-submodules', f"https://github.com/{row['repository']}.git",
                f"+refs/pull/{row['pr']}/merge:refs/maintenance/pr-merge"))
            self.assertEqual(args[7:], ())
            return b''
        if args == ('git', 'rev-parse', '--verify', 'refs/maintenance/pr-merge'):
            return self.ref.encode()
        if args == ('git', 'show', '-s', '--format=%P %T', self.ref):
            return ' '.join(self.details).encode()
        self.fail(f'unexpected invocation {args}')

    def recheck(self):
        with patch.dict(os.environ, self.environment, clear=True), \
                patch.object(sys, 'argv', ['verify.py', str(self.review), '--recheck']), \
                patch.object(verify, 'run', side_effect=self.command):
            verify.main()

    def test_reopened_pr_accepts_current_commit_with_reviewed_parents_and_tree(self):
        self.recheck()

    def test_reject_replaced_event_at_api(self):
        self.pr['merge_commit_sha'] = '2' * 40
        with self.assertRaisesRegex(ValueError, 'differs from event'):
            self.recheck()

    def test_reject_replaced_event_at_remote_ref(self):
        self.ref = '2' * 40
        with self.assertRaisesRegex(ValueError, 'ref differs'):
            self.recheck()

    def test_reject_other_selected_commit(self):
        (self.review / 'selected.json').write_text(json.dumps([dict(self.row, merge='2' * 40)]))
        with self.assertRaisesRegex(ValueError, 'input selection differs'):
            self.recheck()

    def test_reject_changed_tree_or_parent_count_order_and_identity(self):
        base, head, tree = self.details
        for details in ([base, head, '3' * 40], [base, tree], [base, head, head, tree],
                        [head, base, tree], [base, '3' * 40, tree]):
            with self.subTest(details=details):
                self.details = details
                with self.assertRaisesRegex(ValueError, 'parents or tree differ'):
                    self.recheck()

    def test_reject_other_event_repository_or_pr(self):
        for key, invalid in [('GITHUB_REPOSITORY', 'another/paper'), ('GITHUB_REPOSITORY_ID', '0'),
                             ('GITHUB_REF', 'refs/pull/999/merge')]:
            with self.subTest(key=key), patch.dict(self.environment, {key: invalid}):
                with self.assertRaisesRegex(ValueError, 'outside the fixed'):
                    self.recheck()

    def test_reject_changed_pr_identity_or_state(self):
        for obj, key, invalid in (
                (self.pr, 'number', 999), (self.pr, 'state', 'closed'),
                (self.pr['base'], 'ref', 'different'), (self.pr['base'], 'sha', '3' * 40),
                (self.pr['head'], 'sha', '3' * 40), (self.pr['base']['repo'], 'id', 0),
                (self.pr['head']['repo'], 'full_name', 'another/paper')):
            with self.subTest(key=key, invalid=invalid), patch.dict(obj, {key: invalid}):
                with self.assertRaises(ValueError):
                    self.recheck()


if __name__ == '__main__':
    unittest.main()
