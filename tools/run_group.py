"""Run a command so that a timeout or Ctrl-C also stops the processes it started."""

import os
import signal
import subprocess


def run_group(command, timeout=None, **kwargs):
    """Like subprocess.run without check; time and latexmk leave their child running when killed alone."""
    process = subprocess.Popen(command, start_new_session=True, **kwargs)
    try:
        process.wait(timeout=timeout)
    except BaseException:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait()
        raise
    return subprocess.CompletedProcess(command, process.returncode)
