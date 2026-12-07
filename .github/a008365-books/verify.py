"""Bind the four reviewed Books updates to their existing published Lean inputs."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same_tree(repo, earlier, current, paths):
    run('git', 'diff', '--quiet', earlier, current, '--', *paths, cwd=repo)


def prepare(row, directory):
    name, number = row['repository'], row['pr']
    paper = directory / 'paper'
    run('git', 'init', '--quiet', '--bare', str(paper))
    ref = f'refs/pull/{number}/merge'
    pr = json.loads(run('gh', 'api', f'repos/{name}/pulls/{number}'))
    require(pr['state'] == 'open' and pr['base']['ref'] == 'main', 'expected open main PR')
    require(pr['base']['repo']['id'] == row['repository_id'] == pr['head']['repo']['id'], 'repository changed')
    require((pr['base']['sha'], pr['head']['sha'], pr['merge_commit_sha']) ==
            (row['base'], row['head'], row['merge']), 'reviewed base, head or merge changed')
    run('git', 'fetch', '--quiet', '--no-tags', '--no-recurse-submodules',
        f'https://github.com/{name}.git', ref, row['proof_head'], cwd=paper)
    details = run('git', 'show', '-s', '--format=%P %T', row['merge'], cwd=paper).decode().split()
    require(details == [row['base'], row['head'], row['tree']], 'merge parents or tree differ')
    for source in (row['base'], row['proof_head']):
        same_tree(paper, source, row['merge'], row['protected'])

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
        actual = run('git', 'show', f"{row['merge']}:{path}", cwd=paper)
        require(actual == shard['verification'][field].encode(), f'{path} differs from published proof input')
    environment = run('git', 'rev-parse', f"{row['merge']}:lean/environment", cwd=paper).decode().strip()
    require(environment == 'f0af202c84ab43d04b1ce98979eabd4e0db08c32', 'proof environment changed')
    print(f"{name}#{number} {row['merge']} {row['tree']} {row['outcome']}", flush=True)


def main():
    rows = json.loads(Path(__file__).with_name('candidates.json').read_bytes())
    event = os.environ['GITHUB_EVENT_NAME']
    if event == 'pull_request':
        rows = [row for row in rows if row['repository'] == os.environ['GITHUB_REPOSITORY']
                and str(row['repository_id']) == os.environ['GITHUB_REPOSITORY_ID']
                and os.environ['GITHUB_REF'] == f"refs/pull/{row['pr']}/merge"
                and os.environ['GITHUB_SHA'] == row['merge']]
        require(len(rows) == 1, 'this PR is outside the fixed maintenance review')
    else:
        require(event == 'push' and os.environ['GITHUB_REPOSITORY'] == 'the-omega-institute/lean4human-prover-template'
                and os.environ['GITHUB_REF'] == 'refs/heads/policy/a008365-books-v200-maintenance',
                'unexpected source validation context')
    destination = Path(sys.argv[1]).resolve()
    destination.mkdir(parents=True)
    for row in rows:
        directory = destination / str(row['repository_id']) / str(row['pr'])
        directory.mkdir(parents=True)
        prepare(row, directory)
        (directory / 'maintenance.json').write_text(json.dumps(row, indent=2) + '\n')
    (destination / 'selected.json').write_text(json.dumps(rows, indent=2) + '\n')


if __name__ == '__main__':
    main()
