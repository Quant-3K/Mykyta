"""Optional local Chrome smoke check, run from the repository root."""
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Thread
from src.mykyta.observatory import serve
from src.mykyta.world import World
from src.mykyta.track import Track
from src.mykyta.uncertainty import Uncertainty
from src.mykyta.boundary import Config
from src.mykyta.maintenance import Maintenance
from src.mykyta.reflect import Reflect
from src.mykyta.boundary import Boundary
from src.mykyta.individuate import propose as choose
from src.mykyta.mind import propose
from src.mykyta.observatory import cycle


def main(bench):
    chrome = Path(sys.argv[1])
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        if bench in (Track, Maintenance, Uncertainty):
            m = bench.config_type() if bench is not Track else Config()
            factory = Track.create(Path(profile) / "bench.sqlite", m)
        else:
            factory = bench(":memory:")
        with factory as w, serve(w, 0) as server:
            if bench in (Maintenance, Uncertainty):
                w.run(100)
            if bench is Reflect:
                for _ in range(4):
                    cycle(w, propose)
            if bench in (Boundary, Track):
                for _ in range(35):
                    cycle(w, choose)
            failures = []
            def check():
                try:
                    args = [str(chrome), "--headless", "--disable-gpu", "--no-first-run",
                            "--user-data-dir=" + profile, "--virtual-time-budget=5000",
                            "--dump-dom", "http://" + server.host + "/#" + server.token]
                    html = subprocess.check_output(args, timeout=55).decode("utf8")
                    markup = html.split("<script>", 1)[0]
                    cells = markup.count('<div class="tile ')
                    matched = "SHA-256 / " + w_digest in markup
                    if bench is Reflect and ('BENCH 03' not in markup or '<strong>3</strong>' not in markup):
                        raise RuntimeError("Reflection panel did not render")
                    if bench in (Boundary, Track) and ('BENCH 04' not in markup or markup.count('<tr class="port">') != 5):
                        raise RuntimeError("Boundary table did not render")
                    if bench is Maintenance and ("BENCH 05" not in markup or 'id="upkeep" hidden' in markup
                                                 or "Вузол X" not in markup or "Вузол Z" not in markup):
                        raise RuntimeError("Maintenance panel did not render")
                    if bench is Uncertainty and ('BENCH 5.5' not in markup or 'Перевірок' not in markup):
                        raise RuntimeError("Uncertainty panel did not render")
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
    main(World)
    main(Reflect)
    main(Boundary)
    main(Track)
    main(Maintenance)
    main(Uncertainty)
