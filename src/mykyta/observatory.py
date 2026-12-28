"""Loopback-only bench console and headless runner."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import webbrowser
import os

from .world import World, WorldConfig


def isolated(view):
    script = "reflect_driver.py" if "observation" in view else "explorer.py"
    with tempfile.TemporaryDirectory() as folder:
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve().with_name(script))],
                           cwd=folder, text=True, input=json.dumps(view), capture_output=True,
                           timeout=10, check=True)
    return json.loads(r.stdout)


def cycle(world, driver=isolated):
    state = world.snapshot()[1]
    cut = state["cut"]
    while state["phase"] != "terminal" and state["cut"] == cut:
        world.step(driver)
        state = world.snapshot()[1]
    return state


def report(world):
    _, state, chain = world.snapshot()
    rows = () if hasattr(world, "history") else world.db.execute(
        "SELECT state,event FROM journal ORDER BY seq DESC LIMIT 180"
    )
    history = world.history() if hasattr(world, 'history') else []
    for raw, event in rows:
        s = json.loads(raw)
        if s["phase"] == "opening":
            history.append([s["cut"], s["stock"], s["cell"], s["last"],
                            json.loads(event).get("action")])
    if "plant" in state:
        from .maintenance import active
        plant = state["plant"]
        plant["actual"] = active(world.m, plant, max(0, state["cut"]-1))
        plant["rule"] = world.m.rule
        plant["live"] = world.m.live
        del plant["order"], plant["switches"]
    return dict(state=state, history=history, digest=chain, seed=world.m.seed,
                mode=getattr(world.m, 'mode', 'stage2'),
                policy=getattr(world.m, 'policy', None),
                switch=getattr(world.m, 'switch', False))


class Handler(BaseHTTPRequestHandler):
    # Expire speculative browser sockets before they block the SQLite owner.
    timeout = 2

    def log_message(self, *args):
        pass

    def reply(self, content, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.headers.get("Host") != self.server.host:
            return self.send_error(403)
        if self.path == "/":
            return self.reply(Path(__file__).with_name("panel.html").read_bytes(), "text/html")
        if self.path != "/state":
            return self.send_error(404)
        self.reply(json.dumps(report(self.server.world)).encode(), "application/json")

    def do_POST(self):
        server = self.server
        if (self.headers.get("Host") != server.host or self.path != "/step"
                or self.headers.get("Origin") != "http://" + server.host
                or not secrets.compare_digest(self.headers.get("X-Bench", ""), server.token)):
            return self.send_error(403)
        cycle(server.world)
        self.reply(json.dumps(report(server.world)).encode(), "application/json")


def serve(world, port):
    http = HTTPServer(("127.0.0.1", port), Handler)
    http.world = world
    http.host = f"127.0.0.1:{http.server_port}"
    http.token = secrets.token_hex(24)
    return http


def launch(world, port):
    with serve(world, port) as http:
        url = f"http://{http.host}/#{http.token}"
        print("Mykyta Observatory", url, flush=True)
        if not os.environ.get("MYKYTA_NO_BROWSER"):
            try:
                webbrowser.open(url)
            except (OSError, webbrowser.Error):
                print("Open the URL above manually.")
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            print("Stopped at persisted boundary.")


def main(reflective=False, boundary=False):
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=Path("runs/reflect.sqlite" if reflective else "runs/world.sqlite"))
    if reflective:
        parser.add_argument("--capacity", type=int, choices=(1, 2))
        parser.add_argument("--mode", choices=("active", "shadow", "original", "masked"))
        parser.add_argument("--stream", type=int)
    if boundary:
        parser.set_defaults(db=Path("runs/boundary.sqlite"))
        parser.add_argument("--stable", action="store_true")
        parser.add_argument("--policy", choices=("adaptive", "frozen", "none", "blanket", "absent"))
    parser.add_argument("--seed", type=int)
    parser.add_argument("--cuts", type=int)
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    if args.cuts is not None and args.cuts < 0:
        parser.error("Expected nonnegative cuts")
    args.db.parent.mkdir(parents=True, exist_ok=True)
    bench = World
    config = WorldConfig(seed=args.seed) if args.seed is not None else None
    if reflective:
        from .reflect import Config, Reflect
        bench = Reflect
        kwargs = {key: vars(args)[key] for key in ("seed", "capacity", "stream", "mode")
                  if vars(args)[key] is not None}
        if boundary:
            from .boundary import Config, Boundary
            bench = Boundary
            if args.policy:
                kwargs["policy"] = args.policy
            if args.stable:
                kwargs["switch"] = False
        config = Config(**kwargs) if kwargs else None
    with bench(args.db, config) as w:
        if args.cuts is not None:
            for _ in range(args.cuts):
                if cycle(w)["phase"] == "terminal":
                    break
            w.verify()
            print(json.dumps(report(w)))
            return
        launch(w, args.port)


if __name__ == "__main__":
    main()
