"""Run the two-route handoff fixture. Linux, local temporary files only."""
import argparse
import ctypes as C
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
FROM, TO = 0x40, 0x80  # Linux IN_MOVED_FROM and IN_MOVED_TO
HEADER = struct.Struct("=iIII")


def check(test, message):
    if not test:
        raise ValueError(message)


def writer(route):
    # A worker gets no other worker's schedule or observations.
    check(sys.stdin.readline() == "start fixture " + str(Path.cwd()) + "\n",
          "writer requires a new fixture directory")
    for attempt in ("1", "2"):
        with (Path(route) / attempt).open("xb") as f:
            f.write((ROOT / "document.txt").read_bytes())
    print("ready", flush=True)
    for line in sys.stdin:
        attempt = line.strip()
        check(attempt in ("1", "2"), "unexpected local attempt")
        os.replace(Path(route) / attempt, "R/document")
        print("published", flush=True)


def checked_call(function, *args):
    result = function(*args)
    if result < 0:
        err = C.get_errno()
        raise OSError(err, os.strerror(err))
    return result


def observe(base):
    """Create one observer of three directories before either writer starts."""
    libc = C.CDLL(None, use_errno=True)
    fd = checked_call(libc.inotify_init1, os.O_NONBLOCK | os.O_CLOEXEC)
    watch = {}
    try:
        for folder in ("A", "B", "R"):
            wd = checked_call(libc.inotify_add_watch, fd,
                              os.fsencode(base / folder), FROM | TO)
            watch[wd] = folder
        check(len(watch) == 3, "watch collision")
        return fd, watch
    except BaseException:
        os.close(fd)
        raise


def drain(fd, watches):
    # Read after both writers have exited. Replace transient kernel cookies
    # with local sequence numbers, preserving only equality inside this trial.
    cookies = {}
    events = []
    while True:
        try:
            data = os.read(fd, 65536)
        except BlockingIOError:
            return events
        check(data, "unexpected EOF")
        offset = 0
        while offset < len(data):
            wd, mask, cookie, size = HEADER.unpack_from(data, offset)
            offset += HEADER.size
            check(wd in watches and mask in (FROM, TO) and cookie,
                  "unknown watch, dropped events or unexpected event")
            check(0 < size <= len(data) - offset, "short event")
            filename = data[offset:offset+size].split(b"\0", 1)[0].decode("ascii")
            offset += size
            events.append([cookies.setdefault(cookie, len(cookies)+1),
                           "from" if mask == FROM else "to", watches[wd], filename])


def trial(order):
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder)
        for label in ("A", "B", "R"):
            (base / label).mkdir()
        fd, watches = observe(base)
        processes = {}
        try:
            for route in ("A", "B"):
                processes[route] = subprocess.Popen(
                    [sys.executable, "-I", "-B", str(ROOT / "capture.py"), "--writer", route],
                    cwd=folder, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            for proc in processes.values():
                print("start fixture", base.resolve(), file=proc.stdin, flush=True)
                check(proc.stdout.readline() == "ready\n", "worker failed to initialize")
            check(not list((base / "R").iterdir()), "occupied slot")
            for route, attempt in order:
                proc = processes[route]
                print(attempt, file=proc.stdin, flush=True)
                check(proc.stdout.readline() == "published\n", "worker failed to publish")
            for proc in processes.values():
                proc.stdin.close()
                check(proc.wait(timeout=10) == 0, "writer failed")
            events = drain(fd, watches)
            path = base / "R/document"
            digest = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
            return {"schedule": order, "events": events, "final_sha256": digest}
        finally:
            os.close(fd)
            for proc in processes.values():
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
                proc.stdin.close()
                proc.stdout.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--writer", choices=["A", "B"], help=argparse.SUPPRESS)
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    if args.writer:
        writer(args.writer)
        return
    check(sys.platform == "linux", "Live capture needs Linux. Use verify.py for saved data.")
    spec = json.loads((ROOT / "plan.json").read_bytes())
    results = []
    for selected in spec["schedules"]:
        order = list(reversed(selected)) if args.reverse else selected
        results.append(trial(order))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
