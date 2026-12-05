from pathlib import Path

import pytest
import shot_test
from shot_test import FITS, READY, options, shoot

SERVED = """import http.server, json, sys, threading
class Heard(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        with open(sys.argv[-1] + ".sent", "ab") as sent:
            sent.write(self.path.encode() + b" " + body + b"\\n")
        self.send_response(200)
        self.end_headers()
here = http.server.HTTPServer(("127.0.0.1", 0), Heard)
threading.Thread(target=here.serve_forever, daemon=True).start()
phone = f"http://127.0.0.1:{here.server_port}"
print(json.dumps({"pc": "http://127.0.0.1:1", "phone": phone}), flush=True)
sys.stdin.read()"""
SAID = """PASS browser
PASS ready
PASS --send phone volume {"level": 0.5}
PASS --offline
PASS fits 390x844
"""


@pytest.mark.timeout(10)
def test_send_posts_the_command_with_its_body_to_the_port_of_its_role(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(shot_test, "MOCK", SERVED)
    flat = {FITS: {"width": 390, "height": 844, "past": "", "top": ""}}
    steps = ["--send", "phone", "volume", '{"level": 0.5}', "--offline"]
    argv = options(tmp_path, "390x844") + steps
    code, _, _ = shoot(monkeypatch, {READY: True} | flat, argv, None)
    assert (code, capsys.readouterr().out) == (0, SAID)
    posted = (tmp_path / "seed.json.sent").read_text("utf-8")
    assert posted == '/api/command/volume {"level": 0.5}\n'
