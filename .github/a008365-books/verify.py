"""Bind the four reviewed Books updates to their existing published Lean inputs."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same_tree(repo, earlier, current, paths):
    run('git', 'diff', '--quiet', earlier, current, '--', *paths, cwd=repo)


def check_pr_identity(row, pr):
    require(pr['number'] == row['pr'] and pr['base']['ref'] == 'main', 'expected the reviewed main PR')
    for ref in (pr['base'], pr['head']):
        require(ref['repo']['id'] == row['repository_id'], 'reviewed repository changed')
    require((pr['base']['sha'], pr['head']['sha']) == (row['base'], row['head']),
            'reviewed base or head changed')


def reviewed_merge(row, paper, event_sha, *, fetch_proof=False):
    name, number = row['repository'], row['pr']
    pr = json.loads(run('gh', 'api', f'repos/{name}/pulls/{number}'))
    check_pr_identity(row, pr)
    require(pr['state'] == 'open', 'expected open PR')
    require(pr['base']['repo']['full_name'] == name == pr['head']['repo']['full_name'],
            'reviewed repository name changed')
    merge = pr['merge_commit_sha']
    print(f'{name}#{number} event={event_sha} api_merge={merge}', flush=True)
    require(merge and re.fullmatch('[0-9a-f]{40}', merge), 'PR has no current merge SHA')
    remote_ref = f'refs/pull/{number}/merge'
    local_ref = 'refs/maintenance/pr-merge'
    extra_refs = [row['proof_head']] if fetch_proof else []
    if event_sha is not None and event_sha != merge:
        extra_refs.append(event_sha)
    run('git', 'fetch', '--quiet', '--no-tags', '--no-recurse-submodules',
        f'https://github.com/{name}.git', f'+{remote_ref}:{local_ref}', *extra_refs, cwd=paper)
    fetched = run('git', 'rev-parse', '--verify', local_ref, cwd=paper).decode().strip()
    print(f'{remote_ref}={fetched}', flush=True)
    require(merge == fetched, 'fetched PR merge ref differs from the API')
    candidate = event_sha or fetched
    for sha in dict.fromkeys([candidate, fetched]):
        details = run('git', 'show', '-s', '--format=%H %P %T', sha, cwd=paper).decode().split()
        require(details == [sha, row['base'], row['head'], row['tree']],
                f'{sha} merge parents or tree differ: {details}')
    return candidate


def prepare(row, directory, event_sha):
    name, number = row['repository'], row['pr']
    paper = directory / 'paper'
    run('git', 'init', '--quiet', '--bare', str(paper))
    merge = reviewed_merge(row, paper, event_sha, fetch_proof=True)
    for source in (row['base'], row['proof_head']):
        same_tree(paper, source, merge, row['protected'])

    for filename, digest in row['assets'].items():
        run('gh', 'release', 'download', row['release'], '--repo', name, '--pattern', filename,
            '--dir', str(directory))
        require(hashlib.sha256((directory / filename).read_bytes()).hexdigest() == digest, filename)
    plan = json.loads((directory / 'plan.json').read_bytes())
    record = json.loads((directory / 'record.json').read_bytes())
    require(record['outcome'] == row['outcome'], 'published direction differs')
    require(plan['maintenance'] is False and len(plan['shards']) == 1, 'unexpected historical proof plan')
    identity = plan['identity']
    require(identity['harness_revision'] == row['harness'] and identity['head'] == row['proof_head']
            and identity['repository'] == name, 'published proof identity differs')
    shard = plan['shards'][0]
    require(shard['id'] == row['target'], 'target identity differs')
    for field, path in [('target', f"lean/targets/{row['target']}/Target.lean"),
                        ('solution', f"lean/proofs/{row['target']}/Solution.lean")]:
        actual = run('git', 'show', f'{merge}:{path}', cwd=paper)
        require(actual == shard['verification'][field].encode(), f'{path} differs from published proof input')
    environment = run('git', 'rev-parse', f'{merge}:lean/environment', cwd=paper).decode().strip()
    require(environment == 'f0af202c84ab43d04b1ce98979eabd4e0db08c32', 'proof environment changed')
    print(f"{name}#{number} {merge} {row['tree']} {row['outcome']}", flush=True)
    return dict(row, merge=merge)


def main():
    rows = json.loads(Path(__file__).with_name('candidates.json').read_bytes())
    event = os.environ['GITHUB_EVENT_NAME']
    recheck = sys.argv[2:] == ['--recheck']
    require(len(sys.argv) == 2 or recheck, 'expected DIRECTORY [--recheck]')
    event_sha = None
    if event == 'pull_request':
        event_sha = os.environ['GITHUB_SHA']
        rows = [row for row in rows if row['repository'] == os.environ['GITHUB_REPOSITORY']
                and str(row['repository_id']) == os.environ['GITHUB_REPOSITORY_ID']
                and os.environ['GITHUB_REF'] == f"refs/pull/{row['pr']}/merge"]
        require(len(rows) == 1, 'this PR is outside the fixed maintenance review')
        row, = rows
        payload = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_bytes())
        require(payload['action'] in ('opened', 'reopened', 'synchronize')
                and payload['number'] == row['pr']
                and payload['repository']['id'] == row['repository_id']
                and payload['repository']['full_name'] == row['repository'], 'unexpected PR event identity')
        check_pr_identity(row, payload['pull_request'])
        require(re.fullmatch('[0-9a-f]{40}', event_sha), 'expected full Git event SHA')
    else:
        require(not recheck and event == 'push' and os.environ['GITHUB_REPOSITORY'] == 'the-omega-institute/lean4human-prover-template'
                and os.environ['GITHUB_REF'] == 'refs/heads/policy/a008365-books-v200-maintenance',
                'unexpected source validation context')
    destination = Path(sys.argv[1]).resolve()
    selected = destination / 'selected.json'
    if recheck:
        row, = rows
        require(json.loads(selected.read_bytes()) == [dict(row, merge=event_sha)],
                'kernel input selection differs from this event')
        reviewed_merge(row, destination / str(row['repository_id']) / str(row['pr']) / 'paper', event_sha)
        return
    destination.mkdir(parents=True)
    results = []
    for row in rows:
        directory = destination / str(row['repository_id']) / str(row['pr'])
        directory.mkdir(parents=True)
        result = prepare(row, directory, event_sha)
        (directory / 'maintenance.json').write_text(json.dumps(result, indent=2) + '\n')
        results.append(result)
    selected.write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
