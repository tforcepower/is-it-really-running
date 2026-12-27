# is-it-really-running

Your watchdog says that the program is alive. It ended an hour ago. One small tool that looks properly.

## The problem

Nearly every watchdog asks the system whether the process number is taken: `os.kill(pid, 0)`, or `kill -0`. The answer is yes in five cases, and only one of them is good:

| What is true | The usual check |
|---|---|
| it works | alive |
| it has ended, and its parent has not collected it (a zombie) | alive |
| it was halted | alive |
| it hangs and does nothing | alive |
| it ended long ago, and **another** program got its number | alive |

A watchdog of mine was wrong in 20 of 20 trials because of the second line. After the repair it was right in 20 of 20.

## See it happen

```
$ python3 demo.py
works                              usual check: alive  alive.py: RUNNING: started at 2026-12-27 00:35:02
has ended, not collected           usual check: alive  alive.py: ENDED: the program is over; only its number is left until the parent collects it (a zombie)
halted                             usual check: alive  alive.py: STOPPED: the program is halted and does nothing until somebody lets it go on
hangs, last beat 5 minutes ago     usual check: alive  alive.py: HANGING: the process is there, but its last sign of life is 301 seconds old
another program, same number       usual check: alive  alive.py: ANOTHER PROGRAM: the process with this number was started at 2026-12-27 00:35:02 and not at 2020-01-01 00:00:00
has ended, collected               usual check: gone   alive.py: GONE: no process has the number 30554
```

## Use it

```
python3 alive.py 4242
python3 alive.py 4242 --started "2026-01-31 09:15:02"      # the same program, or only the same number?
python3 alive.py 4242 --beat beat.txt --age 30             # and did it do something in the last 30 seconds?
```

In your own program:

```python
from alive import alive, look

process = subprocess.Popen(...)
started = look(process.pid)[1]            # keep both: number and start time are the name of a process
...
answer, why = alive(process.pid, started=started, beat="beat.txt", age=30)
```

The watched program touches a file while it works, for example once for each round of its main loop: `pathlib.Path("beat.txt").touch()`. Do it in the loop that does the work and not in a thread of its own, or the beat goes on while the work stands still.

## Files

| File | What it is |
|---|---|
| `alive.py` | The tool |
| `demo.py`, `test_alive.py` | Five programs in five states, and the tests |

macOS and Linux, Python 3.9 or newer, no other packages. Exit code 0 only for RUNNING. Tests: `python3 -m unittest`

## Limits

- The start time comes from `ps` in whole seconds. Two programs with the same number within one second look the same.
- A start time that you keep over a change between summer and winter time can be one hour off. Keep the clock of a server on UTC.
- In a container the process numbers are those of the container.

## Who wrote it

Thomas Lee, United Kingdom, with the help of AI tools. I build software with AI coding agents and write down what goes wrong on the way. Videos: YouTube, [@tomforce](https://www.youtube.com/@tomforce). More small tools from the same work: [github.com/tforcepower](https://github.com/tforcepower?tab=repositories).

MIT licence.
