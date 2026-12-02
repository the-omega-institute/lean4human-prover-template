"""Exercise the protected workflow's Bash policy with mocked commands."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest


ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github/workflows/paper-proof-decision.yml"
TARGET_STEP = "Bind the run to the PR merge commit and read the protected target"
PROOF_STEP = "Verify the direction and kernel evidence from this run"
LOG = b"Mocked kernel log\n"
LOG_DIGEST = hashlib.sha256(LOG).hexdigest()


def mock_command(name, *args):
    args = list(args)
    name = Path(name).name
    fixture = json.loads(os.environ["PROOF_FIXTURE"])
    run = Path(os.environ["RUNNER_TEMP"])
    if name == "git":
        if args[-2:] == ["rev-parse", "HEAD"]:
            print(os.environ["BASE_SHA"])
        elif args[-5:] == ["rev-list", "--parents", "-n", "1", "FETCH_HEAD"]:
            print(*(os.environ[key] for key in ("GITHUB_SHA", "BASE_SHA", "HEAD_SHA")))
        elif args[-2:] == ["show", f"{os.environ['BASE_SHA']}:lean/targets.json"]:
            print(json.dumps(fixture["target"]))
        elif args[-5:] != ["fetch", "--no-tags", "--no-recurse-submodules", "origin", "refs/pull/1/merge"]:
            raise AssertionError(args)
    elif name == "jq":
        if args[:3] == ["-e", "--arg", "revision"]:
            print(json.dumps(json.load(sys.stdin)))
        elif args == ["-er", "[.kind | strings] | @tsv", str(run / "target.json")]:
            print(json.loads(Path(args[-1]).read_text())["kind"])
        elif args == [
            "-er", "[.kind, .receipt.verdict, .comparison.report_digest] | map(strings) | @tsv",
            str(run / "proof-output" / "receipt.json"),
        ]:
            receipt = json.loads(Path(args[-1]).read_text())
            print(receipt["kind"], receipt["receipt"]["verdict"], receipt["comparison"]["report_digest"], sep="\t")
        else:
            raise AssertionError(args)
    elif name == "mkdir":
        assert args == ["-m", "0777", str(run / "proof-output")]
        Path(args[-1]).mkdir()
    elif name == "docker":
        assert args[-4:] == ["paper-verify", "/input/plan.json", "/opt/lean-workspace", "/scratch/receipt.json"]
        (run / "proof-output/kernel.log").write_bytes(LOG)
        (run / "proof-output/receipt.json").write_text(json.dumps(fixture["receipt"]))
    elif name == "mathesis-proof-harness":
        assert args == ["paper-aggregate", str(run / "plan.json"), str(run / "proof-output/receipt.json")]
        print(fixture["outcome"])
    elif name == "sha256sum":
        assert args == [str(run / "proof-output/kernel.log")]
        print(hashlib.sha256(Path(args[0]).read_bytes()).hexdigest(), args[0])
    else:
        raise AssertionError(name)


class ProofDecisionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(temp.cleanup)
        self.run = Path(temp.name)
        commands = self.run / "bin"
        commands.mkdir()
        checker = self.run / "checker/sdk/proof-harness/target/release"
        checker.mkdir(parents=True)
        for name in ("git", "jq", "mkdir", "docker", "sha256sum", checker / "mathesis-proof-harness"):
            command = commands / name
            command.write_text(
                f"#!{sys.executable}\n"
                f"import runpy, sys\nrunpy.run_path({__file__!r})['mock_command'](*sys.argv)\n"
            )
            command.chmod(0o755)
        self.env = {
            "PATH": str(commands),
            "RUNNER_TEMP": str(self.run),
            "GITHUB_ENV": str(self.run / "env"),
            "GITHUB_OUTPUT": str(self.run / "output"),
            "GITHUB_WORKSPACE": str(self.run),
            "MATHESIS_REVISION": "a" * 40,
            "BASE_SHA": "b" * 40,
            "HEAD_SHA": "c" * 40,
            "GITHUB_SHA": "d" * 40,
            "PR_NUMBER": "1",
            "MATHESIS_APPARMOR_PROFILE": "test",
        }

    def run_step(self, name, **fixture):
        workflow = WORKFLOW.read_text()
        step = workflow.split(f"      - name: {name}\n", 1)[1].split("\n      - ", 1)[0]
        script = re.search(r"^        run: \|\n(.*)", step, re.MULTILINE | re.DOTALL)[1]
        return subprocess.run(
            ["/bin/bash", "--noprofile", "--norc", "-s"], input=textwrap.dedent(script),
            env={**self.env, "PROOF_FIXTURE": json.dumps(fixture)},
            cwd=self.run, text=True, capture_output=True, timeout=10,
        )

    def test_target_selection_accepts_only_the_two_supported_kinds(self):
        for kind in ("written-result", "open-question", "unknown"):
            with self.subTest(kind=kind):
                env = Path(self.env["GITHUB_ENV"])
                env.unlink(missing_ok=True)
                result = self.run_step(TARGET_STEP, target={"kind": kind})
                if kind == "unknown":
                    self.assertNotEqual(result.returncode, 0)
                    self.assertFalse(env.exists())
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(env.read_text(), f"TARGET_KIND={kind}\n")

    def check_proof(self, kind, outcome, verdict, *, direction="", receipt_kind=None, digest=LOG_DIGEST):
        self.env["TARGET_KIND"] = kind
        result = self.run_step(
            PROOF_STEP, outcome=outcome,
            receipt={
                "kind": receipt_kind or kind,
                "receipt": {"verdict": verdict},
                "comparison": {"report_digest": digest},
            },
        )
        output = Path(self.env["GITHUB_OUTPUT"])
        if direction:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(output.read_text(), f"direction={direction}\nmathesis_outcome={outcome}\n")
            self.assertEqual(json.loads((self.run / "proof-output/receipt.json").read_text())["receipt"]["verdict"], verdict)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(output.exists())

    def test_open_question_proof(self):
        self.check_proof("open-question", "proved", "proved", direction="proved")

    def test_open_question_disproof(self):
        self.check_proof("open-question", "disproved", "disproved", direction="disproved")

    def test_written_result_proof(self):
        self.check_proof("written-result", "proved", "proved", direction="proved")

    def test_written_result_source_conflict(self):
        self.check_proof("written-result", "source-conflict", "disproved", direction="disproved")

    def test_open_question_source_conflict_is_rejected(self):
        self.check_proof("open-question", "source-conflict", "disproved")

    def test_written_result_plain_disproved_outcome_is_rejected(self):
        self.check_proof("written-result", "disproved", "disproved")

    def test_receipt_kind_must_match(self):
        self.check_proof("written-result", "source-conflict", "disproved", receipt_kind="open-question")

    def test_receipt_verdict_must_match(self):
        self.check_proof("written-result", "source-conflict", "proved")

    def test_kernel_log_digest_must_match(self):
        self.check_proof("written-result", "source-conflict", "disproved", digest="0" * 64)
