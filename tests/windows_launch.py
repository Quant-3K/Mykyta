"""Execute the actual Windows launchers against disposable histories."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.request import Request, urlopen
from urllib.parse import urldefrag


def check(value, msg):
    if not value:
        raise RuntimeError(msg)


def launch(name, folder, env, expect, batch):
    cmd = ["cmd.exe", "/d", "/c", name]
    if batch:
        r = subprocess.run(cmd, cwd=folder, env=env, input=b"", capture_output=True, timeout=180)
        check(r.returncode == expect, (name, r.returncode, r.stdout[-500:], r.stderr[-500:]))
        print("BATCH", name, r.returncode, flush=True)
        return
    child = subprocess.Popen(cmd, cwd=folder, env=env, stdout=subprocess.PIPE,
                             stdin=subprocess.DEVNULL)
    try:
        line = child.stdout.readline().decode().strip()
        check(line.startswith("Mykyta Observatory http://127.0.0.1:"), name)
        address, token = urldefrag(line.split()[-1])
        with urlopen(address + "state", timeout=10) as r:
            state = json.load(r)["state"]
        check(state["cut"] == expect, name)
        req = Request(address + "step", method="POST",
                      headers={"Origin": address.rstrip("/"), "X-Bench": token})
        with urlopen(req, timeout=20) as r:
            check(json.load(r)["state"]["cut"] == expect+1, name)
        print("OBSERVATORY", name, expect, expect+1, flush=True)
    finally:
        if child.poll() is None:
            subprocess.run(["taskkill", "/PID", str(child.pid), "/T", "/F"],
                           stdout=subprocess.DEVNULL, check=False)
        child.wait(timeout=10)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as folder:
        project = Path(folder) / "Mykyta test 01"
        shutil.copytree(root, project, ignore=shutil.ignore_patterns(".git", "runs", "__pycache__"))
        env = dict(os.environ, MYKYTA_NO_BROWSER="1", MYKYTA_UNATTENDED="1")
        launch("AUDIT.bat", project, env, 2, True)
        launch("START.bat", project, env, 0, True)
        for name in ("STAGE2.bat", "STAGE3.bat", "STAGE4.bat", "STAGE5.bat", "STAGE55.bat", "STAGE6.bat", "STAGE65.bat", "STAGE7.bat", "MYKYTA.bat"):
            launch(name, project, env, 0, False)
        launch("MYKYTA.bat", project, env, 1, False)
        launch("AUDIT.bat", project, env, 0, True)
        launch("AUDIT5.bat", project, env, 0, True)
        launch("AUDIT55.bat", project, env, 0, True)
        launch("AUDIT6.bat", project, env, 0, True)
        launch("AUDIT65.bat", project, env, 0, True)
        launch("AUDIT66.bat", project, env, 0, True)
        launch("AUDIT7.bat", project, env, 0, True)
        launch("AUDIT75.bat", project, env, 0, True)
        launch("TEST.bat", project, env, 0, True)
        fallback = dict(env, PATH=os.pathsep.join([str(Path(sys.executable).parent),
                        os.path.join(os.environ["SystemRoot"], "System32")]))
        launch("START.bat", project, fallback, 0, True)
