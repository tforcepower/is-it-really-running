#!/usr/bin/env python3
"""alive.py - is the program really running?

    python3 alive.py 4242                                     look at one process
    python3 alive.py 4242 --started "2026-01-31 09:15:02"     and make sure that it is still the same one
    python3 alive.py 4242 --beat beat.txt --age 30            and that it wrote its sign of life in the last 30 seconds

The usual check, os.kill(pid, 0) or "kill -0", only asks whether the number is taken. It says yes for a program that has
ended and was not collected by its parent, for another program that got the same number, and for one that hangs.

Answers: RUNNING, ENDED (a zombie), GONE, ANOTHER PROGRAM, STOPPED, HANGING. Exit code: 0 running, 1 not, 2 wrong use.
macOS and Linux, Python 3.9 or newer, no other packages."""
import argparse
import datetime
import os
import subprocess
import sys
import time

FORM = "%Y-%m-%d %H:%M:%S"


def look(pid):
    """(state letters, start time as text) from ps, or None when there is no such process."""
    english = dict(os.environ, LC_ALL="C")                  # else ps writes the month in the language of the user
    done = subprocess.run(["ps", "-o", "stat=,lstart=", "-p", str(pid)], capture_output=True, text=True, env=english)
    words = done.stdout.split()
    if not words:
        return None
    start = datetime.datetime.strptime(" ".join(words[1:6]), "%a %b %d %H:%M:%S %Y") if len(words) >= 6 else None
    return words[0], start.strftime(FORM) if start else ""


def alive(pid, started=None, beat=None, age=30.0):
    """(answer, explanation). Keep `started` when you start a program: it is the second half of its name."""
    found = look(pid)
    if found is None:
        return "GONE", f"no process has the number {pid}"
    state, start = found
    if state.startswith("Z"):
        return "ENDED", "the program is over; only its number is left until the parent collects it (a zombie)"
    if started and start and abs((datetime.datetime.strptime(started, FORM) - datetime.datetime.strptime(start, FORM)).total_seconds()) > 1:
        return "ANOTHER PROGRAM", f"the process with this number was started at {start} and not at {started}"
    if state.startswith("T"):
        return "STOPPED", "the program is halted and does nothing until somebody lets it go on"
    if beat:
        try:
            old = time.time() - os.path.getmtime(beat)
        except OSError:
            return "HANGING", f"there is no sign of life: {beat} is not there"
        if old > age:
            return "HANGING", f"the process is there, but its last sign of life is {old:.0f} seconds old"
    return "RUNNING", f"started at {start}"


def usual_check(pid):
    """What most programs do."""
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def main(argv=None):
    parser = argparse.ArgumentParser(description="Is the program really running?")
    parser.add_argument("pid", type=int)
    parser.add_argument("--started", help='the start time, as "2026-01-31 09:15:02"')
    parser.add_argument("--beat", help="a file that the program touches while it works")
    parser.add_argument("--age", type=float, default=30, help="the oldest good sign of life, in seconds")
    a = parser.parse_args(argv)
    if a.pid < 1:
        parser.error("a process number is 1 or more")
    if a.started:
        try:
            datetime.datetime.strptime(a.started, FORM)
        except ValueError:
            parser.error('write the start time as "2026-01-31 09:15:02"')
    answer, why = alive(a.pid, a.started, a.beat, a.age)
    print(f"{answer}: {why}")
    return 0 if answer == "RUNNING" else 1


if __name__ == "__main__":
    sys.exit(main())
