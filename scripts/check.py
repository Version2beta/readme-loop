#!/usr/bin/env python3
"""Run trusted acceptance commands once, serially. Not a sandbox or model loop."""
import argparse
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


class Interrupted(Exception):
    def __init__(self, signum):
        self.signum = signum


def positive_seconds(value):
    try:
        seconds = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError("timeout must be a positive finite number")
    if not math.isfinite(seconds) or seconds <= 0:
        raise argparse.ArgumentTypeError("timeout must be a positive finite number")
    return seconds


def zombie_only_group(pgid):
    """Confirm macOS's EPERM case without hiding permission failures on live work."""
    try:
        result = subprocess.run(["ps", "-o", "pgid=,stat=", "-g", str(pgid)],
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                text=True, timeout=1)
    except (OSError, subprocess.TimeoutExpired):
        return False
    if result.returncode != 0:
        return False
    states = []
    for line in result.stdout.splitlines():
        fields = line.split()
        if len(fields) != 2 or fields[0] != str(pgid):
            return False
        states.append(fields[1])
    return bool(states) and all(state.startswith("Z") for state in states)


def wait_without_reaping(process):
    """Give TERM up to a second without releasing the leader's PID identity."""
    if not hasattr(os, "waitid") or not hasattr(os, "WNOWAIT"):
        time.sleep(1)
        return
    deadline = time.monotonic() + 1
    while time.monotonic() < deadline:
        if os.waitid(os.P_PID, process.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is not None:
            return
        time.sleep(0.01)


def stop_group(process):
    """Do not leave same-group children running when their shell exits first."""
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    except PermissionError:
        if sys.platform == "darwin" and zombie_only_group(process.pid):
            process.wait()
            return
        raise
    # Keep the group leader unreaped until the final group signal. Reaping it
    # early can release/reuse its PID while same-group children still exist.
    # A zombie leader retains the identity until cleanup's last signal.
    wait_without_reaping(process)
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    except PermissionError:
        # Darwin reports EPERM when only zombies remain. Verify that exact case;
        # failed inspection or any live member must still fail cleanup visibly.
        if sys.platform != "darwin" or not zombie_only_group(process.pid):
            raise
    process.wait()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Run each trusted Bash command once; stop at the first failure.",
        epilog=("Not a sandbox. Only run trusted deterministic commands that do not launch "
                "agents or call models. Commands keep their own side effects."),
    )
    parser.add_argument("--cwd", type=Path, default=Path.cwd(), help="project directory")
    parser.add_argument("--timeout", type=positive_seconds, default=300,
                        help="per-command seconds (default: 300)")
    parser.add_argument("commands", nargs="+", help="quoted commands; use -- before them")
    args = parser.parse_args(argv)
    if os.name != "posix":
        parser.error("a POSIX system with Bash is required")
    if not args.cwd.is_dir():
        parser.error("--cwd must be an existing directory")
    if any(not command.strip() for command in args.commands):
        parser.error("commands must not be blank")

    spawning = False
    pending_signal = None

    def interrupt(signum, _frame):
        nonlocal pending_signal
        if spawning:
            # Finish obtaining the child handle before interruption can unwind.
            pending_signal = signum
        else:
            raise Interrupted(signum)

    previous = {sig: signal.signal(sig, interrupt) for sig in (signal.SIGINT, signal.SIGTERM)}

    def report_stop(process, label, message):
        # Do not let a second signal interrupt cleanup.
        for sig in previous:
            signal.signal(sig, signal.SIG_IGN)
        # Cleanup must not depend on a writable diagnostic stream.
        cleanup_error = None
        if process is not None:
            try:
                stop_group(process)
            except OSError as exc:
                cleanup_error = exc

        try:
            print(message, file=sys.stderr, flush=True)
            if cleanup_error is not None:
                print(f"CLEANUP FAILED {label}: {cleanup_error}. Check for remaining processes "
                      "and partial effects before retrying.", file=sys.stderr, flush=True)
            elif process is not None:
                print("Check for partial effects before retrying; stopping does not roll back changes.",
                      file=sys.stderr, flush=True)
        except OSError:
            # Python may retry a failed buffered write at exit and replace the
            # exit status. Drain that buffer to /dev/null instead.
            try:
                with open(os.devnull, "w") as sink:
                    os.dup2(sink.fileno(), sys.stderr.fileno())
            except OSError:
                pass  # Cleanup has already run; there is no usable diagnostic stream.

    try:
        for index, command in enumerate(args.commands, 1):
            label = f"check {index}/{len(args.commands)}"
            print(f"RUN  {label}", flush=True)
            start = time.monotonic()
            process = None
            try:
                spawning = True
                try:
                    process = subprocess.Popen(["bash", "-c", command], cwd=args.cwd,
                                               start_new_session=True)
                finally:
                    spawning = False
                if pending_signal is not None:
                    raise Interrupted(pending_signal)
                rc = process.wait(timeout=args.timeout)
            except subprocess.TimeoutExpired:
                report_stop(process, label, f"TIMEOUT {label} after {args.timeout:g}s")
                return 124
            except Interrupted as exc:
                report_stop(process, label, f"INTERRUPTED {label} (signal {exc.signum})")
                return 128 + exc.signum
            except OSError as exc:
                print(f"ERROR {label}: {exc}", file=sys.stderr, flush=True)
                if process is None:
                    print("Check that Bash is on PATH and that the working directory is accessible.",
                          file=sys.stderr, flush=True)
                return 2
            if rc < 0:
                rc = 128 - rc
            result = "PASS" if rc == 0 else "FAIL"
            print(f"{result} {label} ({time.monotonic() - start:.3f}s; exit {rc})", flush=True)
            if rc:
                return rc
        return 0
    except Interrupted as exc:
        return 128 + exc.signum
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)


if __name__ == "__main__":
    sys.exit(main())
