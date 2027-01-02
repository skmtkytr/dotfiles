import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "private_dot_paseo/modify_private_config.json"
BEGIN = "<!-- paseo-host:begin -->"
END = "<!-- paseo-host:end -->"


def modify(data):
    return subprocess.run([sys.executable, "-I", SCRIPT], input=data,
                          capture_output=True, check=True).stdout


def config(prompt):
    return json.dumps({"daemon": {"appendSystemPrompt": prompt}}).encode()


class PaseoTest(unittest.TestCase):
    def test_missing_file(self):
        self.assertEqual(modify(b""), b"")

    def test_insert_and_preserve(self):
        block = json.loads(modify(b"{}"))["daemon"]["appendSystemPrompt"]
        self.assertTrue(block.startswith(BEGIN) and block.endswith(END))
        self.assertIn("~/.agents/skills/paseo-orchestrator/SKILL.md", block)
        self.assertIn("DUO_WORKER", block)
        self.assertIn("明示的に有効化された親だけが実装合意後", block)
        for prompt in (None, "", "既存指示  \r\n"):
            original = {"other": [True, None], "daemon": {"permissions": {"allow": False}}}
            if prompt is not None:
                original["daemon"]["appendSystemPrompt"] = prompt
            result = json.loads(modify(json.dumps(original).encode()))
            original["daemon"]["appendSystemPrompt"] = (prompt + "\n\n" if prompt else "") + block
            self.assertEqual(result, original)

    def test_update_and_noop(self):
        block = json.loads(modify(b"{}"))["daemon"]["appendSystemPrompt"]
        old = f"前  \n{BEGIN}\n旧版\n{END}\n後"
        result = json.loads(modify(config(old)))
        self.assertEqual(result, json.loads(config(f"前  \n{block}\n後")))
        raw = b" \t" + json.dumps(result, separators=(",", ":")).encode() + b"\r\n"
        self.assertEqual(modify(raw), raw)
        precise = b'{"value":0.1234567890123456789,' + raw.split(b"{", 1)[1]
        self.assertEqual(modify(precise), precise)

    def test_reject_unsafe_input(self):
        invalid_noop = b'{"value":NaN,' + modify(b"{}")[1:]
        for data in (b" ", b"{", b"[]", b"\xff", invalid_noop, b'{"daemon":null}',
                     b'{"value": 0.1234567890123456789}', b'{"value":Infinity}',
                     b'{"x":1,"x":2}', config(False), config(None), config(BEGIN[:-2]),
                     config(f"前{BEGIN}\n旧版\n{END}"), config(f"{BEGIN}\n{END}後"),
                     config(BEGIN), config(END), config(f"{END}\n{BEGIN}"),
                     config(f"{BEGIN}\n{END}\n{BEGIN}\n{END}")):
            with self.subTest(data=data):
                with self.assertRaises(subprocess.CalledProcessError) as exc:
                    modify(data)
                self.assertEqual(exc.exception.returncode, 1)
                self.assertEqual(exc.exception.stdout, b"")


if __name__ == "__main__":
    unittest.main()
