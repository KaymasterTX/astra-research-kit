"""Run locally with python -B -m unittest -v. No login, subprocesses or network."""
import io
import json
import tempfile
import time
import unittest
import uuid
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import ultra_rounds as kit


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.gettempdir()) / ("rounds-" + uuid.uuid4().hex)
        self.root.mkdir()
        self.addCleanup(self.clean_fixture)
        self.brief = self.root / "brief.md"
        self.brief.write_text("仅供测试的材料", encoding="utf-8")
        self.out = self.root / "run"
        self.args = ["--brief", str(self.brief), "--out", str(self.out)]
        for replacement in [
            patch.object(kit.shutil, "which", return_value="unavailable-mock"),
            patch.object(kit.subprocess, "Popen", side_effect=AssertionError("离线测试不得启动 CLI")),
            redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()),
        ]:
            replacement.__enter__()
            self.addCleanup(replacement.__exit__, None, None, None)

    def clean_fixture(self):
        for directory in (self.root / "run", self.root):
            if directory.is_dir():
                for file in directory.iterdir():
                    file.unlink()
                directory.rmdir()

    def test_preview_without_model_or_output(self):
        self.assertEqual(kit.main(self.args), 0)
        self.assertFalse(self.out.exists())
        command = kit.make_command("codex", 0, False, 1)
        for token in ["read-only", "--no-subagents", "disabled", "--no-read-memories"]:
            self.assertIn(token, command)
        self.assertNotIn("--model", command)
        self.assertNotIn("--effort", command)

    def test_optional_web_agents_model(self):
        command = kit.make_command("codex", 2, True, 2, "example-model", "high")
        for token in ["agents.max_concurrent_threads_per_session=2", "--subagents",
                      "live", "example-model", "high", "02.json"]:
            self.assertIn(token, command)

    def test_block_existing_output(self):
        self.out.mkdir()
        with self.assertRaises(SystemExit):
            kit.main(self.args + ["--run"])

    def test_invalid_brief_encoding(self):
        self.brief.write_bytes(b"\xff\xfeX\x00")
        with redirect_stderr(io.StringIO()) as errors, self.assertRaises(SystemExit) as stopped:
            kit.main(self.args + ["--run"])
        self.assertEqual(stopped.exception.code, 2)
        self.assertIn("UTF-8", errors.getvalue())
        self.assertNotIn("Traceback", errors.getvalue())
        self.assertFalse(self.out.exists())

    def test_handoff_and_early_finish(self):
        prompts = []

        def simulate(cmd, folder, number, prompt, deadline):
            prompts.append(prompt)
            reply = {"decision": "next" if number == 1 else "done", "report": f"报告 {number}"}
            (folder / f"{number:02}.json").write_text(json.dumps(reply), encoding="utf-8")
            return ""

        with patch.object(kit, "invoke", side_effect=simulate):
            self.assertEqual(kit.main(self.args + ["--run"]), 0)
        self.assertEqual(len(prompts), 2)
        self.assertIn("报告 1", prompts[1])
        self.assertEqual((self.out / "STOP_REASON.txt").read_text().strip(), "done")

    def test_invalid_output(self):
        path = self.root / "bad.json"
        for invalid in [{"decision": "done"}, {"decision": "go", "report": "1"},
                        {"decision": "done", "report": "  "}]:
            path.write_text(json.dumps(invalid), encoding="utf-8")
            with self.assertRaises(ValueError):
                kit.read_result(path)

    def test_timeout_and_stop(self):
        self.assertEqual(kit.stop_reason(self.root, time.monotonic() - 1), "timeout")
        (self.root / "STOP").touch()
        self.assertEqual(kit.stop_reason(self.root, time.monotonic() + 60), "STOP")

    def test_repeat_detection(self):
        def repeat(cmd, folder, number, prompt, deadline):
            reply = {"decision": "next", "report": "same"}
            (folder / f"{number:02}.json").write_text(json.dumps(reply), encoding="utf-8")
            return ""

        with patch.object(kit, "invoke", side_effect=repeat):
            self.assertEqual(kit.main(self.args + ["--run"]), 2)
        self.assertEqual((self.out / "STOP_REASON.txt").read_text().strip(), "duplicate")


if __name__ == "__main__":
    unittest.main()
