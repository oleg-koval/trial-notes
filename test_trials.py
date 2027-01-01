import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Trials(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = tmp.name

    def cli(self, action, data=None, project="one", code=0):
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                str(Path(__file__).with_name("trial-notes")),
                action,
                project,
            ],
            check=False,
            input=json.dumps(data),
            text=True,
            capture_output=True,
            env=dict(os.environ, HOME=self.home),
        )
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn("PRIVATE", result.stdout + result.stderr)
        return json.loads(result.stdout) if not code else None

    def test_isolation(self):
        row = {"alias": "t01", "stage": "setup", "friction": "PRIVATE"}
        self.assertEqual(self.cli("put", row)["setup"], 1)
        self.assertEqual(self.cli("summary", project="two")["setup"], 0)
        self.cli("put", row, project="../two", code=2)
        self.cli("put", dict(row, stage="confirmed"), code=2)
        self.assertEqual(self.cli("summary")["confirmed"], 0)

    def test_repeat(self):
        row = {
            "alias": "t01",
            "stage": "confirmed",
            "own_repo": True,
            "independent": True,
            "task": "PRIVATE",
            "result": "failed",
        }
        self.cli("put", row)
        result = self.cli("put", dict(row, stage="repeat", second_task="another bug"))
        self.assertEqual((result["confirmed"], result["repeat"]), (1, 1))

    def test_interview_hook_and_withdrawal(self):
        hook = Path(__file__).parent / "hooks/after-interview"
        row = {
            "alias": "t03",
            "stage": "quit",
            "walkthrough": ["installed", "PRIVATE"],
            "next_action": "manual",
        }
        result = subprocess.run(
            [str(hook), "one"],
            input=json.dumps(row),
            text=True,
            capture_output=True,
            env=dict(os.environ, HOME=self.home),
            check=True,
        )
        self.assertNotIn("PRIVATE", result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["quit_walks"], 1)
        state = Path(self.home) / ".local/state/trial-notes/one.json"
        self.assertEqual(state.stat().st_mode & 0o777, 0o600)
        self.assertEqual(state.parent.stat().st_mode & 0o777, 0o700)
        self.cli("put", dict(row, stage="confirmed", independent="yes"), code=2)
        self.assertEqual(self.cli("summary")["quit"], 1)
        self.assertEqual(self.cli("forget", {"alias": "t03"})["walks"], 0)
        self.assertEqual(json.loads(state.read_text()), {})

    def test_bad_evidence(self):
        row = {
            "alias": "t01",
            "stage": "confirmed",
            "independent": True,
            "own_repo": True,
            "task": "PRIVATE",
            "result": "failed",
        }
        for change in [
            {"task": " "},
            {"own_repo": False},
            {"independent": 1},
            {"stage": "repeat"},
            {"walkthrough": ["only"]},
            {"email": "PRIVATE"},
            {"alias": "../../x"},
        ]:
            self.cli("put", dict(row, **change), code=2)
        self.assertEqual(self.cli("summary")["confirmed"], 0)
