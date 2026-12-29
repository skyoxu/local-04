"""Write exclusive offline receipts before accepting any subprocess output. ADR-0044."""
import subprocess

from inputs220 import digest, require, save


def receipt(cmd, timeout, raw, payload=None, stderr=b"", code=0, error=""):
    return dict(cmd=cmd, timeout=timeout, input=digest(payload or b""), output=digest(raw),
                stderr=digest(stderr), code=code, error=error)


def execute(cmd, cwd, dest, timeout, payload=None, expected=0):
    require(not dest.exists(), "receipt already exists")
    try:
        child = subprocess.run(cmd, cwd=cwd, timeout=timeout, capture_output=True, input=payload,
                               stdin=None if payload is not None else subprocess.DEVNULL)
    except (subprocess.TimeoutExpired, OSError) as exc:
        save(dest, receipt(cmd, timeout, getattr(exc, "stdout", None) or b"", payload,
                           getattr(exc, "stderr", None) or b"", None, type(exc).__name__))
        raise ValueError("reader unavailable") from exc
    stamp = receipt(cmd, timeout, child.stdout, payload, child.stderr, child.returncode)
    save(dest, stamp)
    require(child.returncode == expected and not child.stderr, "reader exit")
    return child.stdout, stamp
