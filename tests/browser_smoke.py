"""Optional local Chrome smoke check, run from the repository root."""
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Thread
from src.mykyta.observatory import serve
from src.mykyta.world import World


def main():
    chrome = Path(sys.argv[1])
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        with World(":memory:") as w, serve(w, 0) as server:
            failures = []
            def check():
                try:
                    args = [str(chrome), "--headless", "--disable-gpu", "--no-first-run",
                            "--user-data-dir=" + profile, "--virtual-time-budget=5000",
                            "--dump-dom", "http://" + server.host + "/#" + server.token]
                    html = subprocess.check_output(args, timeout=35).decode("utf8")
                    markup = html.split("<script>", 1)[0]
                    cells = markup.count('<div class="tile ')
                    matched = "SHA-256 / " + w_digest in markup
                    if cells != 25 or not matched:
                        raise RuntimeError(f"Board cells={cells}, digest={matched}, size={len(html)}")
                    print("Chrome rendered 25 cells and current journal digest")
                except BaseException as exc:
                    failures.append(exc)
                finally:
                    server.shutdown()
            w_digest = w.snapshot()[2]
            thread = Thread(target=check)
            thread.start()
            server.serve_forever(poll_interval=0.1)
            thread.join()
            if failures:
                raise failures[0]


if __name__ == "__main__":
    main()
