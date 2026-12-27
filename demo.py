"""Five programs, and what two checks say about them. Run: python3 demo.py"""
import os
import signal
import subprocess
import sys
import tempfile
import time

import alive


def child(code):
    return subprocess.Popen([sys.executable, "-c", code])


def show(name, pid, **k):
    print(f"{name:34} usual check: {'alive' if alive.usual_check(pid) else 'gone':6} alive.py: {': '.join(alive.alive(pid, **k))}")


def main():
    with tempfile.TemporaryDirectory() as folder:
        beat = os.path.join(folder, "beat.txt")
        open(beat, "w").close()
        works, over, halted, hangs = (child("import time; time.sleep(60)"), child("pass"), child("import time; time.sleep(60)"),
                                      child("import time; time.sleep(60)"))
        try:
            os.kill(halted.pid, signal.SIGSTOP)
            os.utime(beat, (time.time() - 300, time.time() - 300))
            time.sleep(1)                                   # 'over' has ended now, and nobody has collected it
            show("works", works.pid)
            show("has ended, not collected", over.pid)
            show("halted", halted.pid)
            show("hangs, last beat 5 minutes ago", hangs.pid, beat=beat, age=30)
            show("another program, same number", works.pid, started="2020-01-01 00:00:00")
            over.wait()
            show("has ended, collected", over.pid)
        finally:
            for process in (works, halted, hangs):
                process.kill()
                process.wait()


if __name__ == "__main__":
    main()
