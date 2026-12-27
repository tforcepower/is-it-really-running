import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest

import alive


class Alive(unittest.TestCase):
    def start(self, code="import time; time.sleep(30)"):
        process = subprocess.Popen([sys.executable, "-c", code])
        self.addCleanup(process.wait)
        self.addCleanup(process.kill)
        return process

    def wait_for(self, pid, answer, **k):
        for _ in range(50):
            if alive.alive(pid, **k)[0] == answer:
                return
            time.sleep(0.1)
        self.fail(f"{alive.alive(pid, **k)} and not {answer}")

    def test_running(self):
        self.wait_for(self.start().pid, "RUNNING")

    def test_the_usual_check_is_wrong_for_a_zombie(self):
        process = self.start("pass")
        self.wait_for(process.pid, "ENDED")
        self.assertTrue(alive.usual_check(process.pid))     # and this is why the tool exists
        process.wait()
        self.assertEqual(alive.alive(process.pid)[0], "GONE")

    def test_same_number_other_start(self):
        pid = self.start().pid
        self.assertEqual(alive.alive(pid, started=alive.look(pid)[1])[0], "RUNNING")
        self.assertEqual(alive.alive(pid, started="2020-01-01 00:00:00")[0], "ANOTHER PROGRAM")

    def test_halted(self):
        pid = self.start().pid
        os.kill(pid, signal.SIGSTOP)
        self.wait_for(pid, "STOPPED")

    def test_the_sign_of_life(self):
        pid = self.start().pid
        with tempfile.NamedTemporaryFile() as beat:
            self.assertEqual(alive.alive(pid, beat=beat.name, age=30)[0], "RUNNING")
            os.utime(beat.name, (time.time() - 60, time.time() - 60))
            self.assertEqual(alive.alive(pid, beat=beat.name, age=30)[0], "HANGING")
        self.assertEqual(alive.alive(pid, beat=beat.name, age=30)[0], "HANGING")

    def test_exit_codes(self):
        run = lambda *a: subprocess.run([sys.executable, "alive.py", *a], capture_output=True).returncode
        self.assertEqual(run(str(os.getpid())), 0)
        self.assertEqual(run(str(os.getpid()), "--started", "2020-01-01 00:00:00"), 1)
        self.assertEqual(run("0"), 2)
        self.assertEqual(run(str(os.getpid()), "--started", "yesterday"), 2)


if __name__ == "__main__":
    unittest.main()
