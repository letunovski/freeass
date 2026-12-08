import http.server
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

SCRIPT = Path(__file__).with_name("freeass.py")


class TestCLI(unittest.TestCase):
    def play(self, answer, name="bash"):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            work = tmp / "copy"
            work.mkdir()
            marker = tmp / "argv.json"
            docker = tmp / "docker"
            docker.write_text(
                f"#!{sys.executable}\nimport json, os, sys\n"
                "open(os.environ['FREEASS_TEST_MARKER'], 'w').write(json.dumps(sys.argv[1:]))\n"
                "print('mock Bash output')\n"
            )
            docker.chmod(0o700)
            seen = []

            class API(http.server.BaseHTTPRequestHandler):
                def log_message(self, *_):
                    pass

                def do_POST(self):
                    req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                    seen.append((self.path, req))
                    if len(seen) == 1:
                        msg = {"content": None, "tool_calls": [
                            {"id": "test1", "type": "function",
                             "function": {"name": name, "arguments": '{"command":"pwd"}'}}
                        ]}
                    else:
                        msg = {"content": "Done."}
                    response = json.dumps({"choices": [{"message": msg}]}).encode()
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(response)

            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), API) as server:
                thread = threading.Thread(target=server.serve_forever)
                thread.start()
                try:
                    env = os.environ | {"PATH": str(tmp) + os.pathsep + os.environ["PATH"],
                                        "FREEASS_TEST_MARKER": str(marker), "FREEASS_API_KEY": ""}
                    p = subprocess.run(
                        [sys.executable, str(SCRIPT), "--model", "mock", "--work", str(work),
                         "--api", f"http://127.0.0.1:{server.server_port}/v1", "--no-thinking",
                         "--metrics", str(tmp / "metrics.json"), "Read cwd"],
                        input=answer, text=True, capture_output=True, timeout=10, env=env,
                    )
                finally:
                    server.shutdown()
                    thread.join()
            metrics = json.loads((tmp / "metrics.json").read_text())
            self.assertEqual(metrics["api_calls"], len(seen))
            self.assertEqual(seen[0][1]["thinking"], {"type": "disabled"})
            return p, seen, json.loads(marker.read_text()) if marker.exists() else None

    def test_roundtrip(self):
        p, seen, argv = self.play("y\n")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("Done.", p.stdout)
        self.assertEqual(seen[0][0], "/v1/chat/completions")
        self.assertEqual([x["function"]["name"] for x in seen[0][1]["tools"]], ["bash"])
        self.assertIn("mock Bash output", seen[1][1]["messages"][-1]["content"])
        self.assertIn("--network=none", argv)
        self.assertEqual(argv.count("--mount"), 1)
        self.assertEqual(argv[-2:], ["-c", "pwd"])

    def test_declined_command_never_runs(self):
        p, seen, argv = self.play("n\n")
        self.assertEqual(p.returncode, 2)
        self.assertIsNone(argv)
        self.assertEqual(len(seen), 1)

    def test_other_tool_never_runs(self):
        p, seen, argv = self.play("", name="anything_else")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIsNone(argv)
        self.assertIn("Invalid tool call", seen[1][1]["messages"][-1]["content"])


if __name__ == "__main__":
    unittest.main()
