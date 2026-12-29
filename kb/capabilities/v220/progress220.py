"""Keep per-step diagnostics for the offline CLI only. ADR-0044."""
from contextlib import contextmanager
import json


@contextmanager
def journal(path):
    with path.open("x", encoding="utf8", newline="\n") as f:
        def emit(step, **kw):
            f.write(json.dumps(dict(step=step, **kw), allow_nan=False) + "\n")
            f.flush()
        emit("start")
        try:
            yield emit
        except BaseException as error:
            emit("failed", error=type(error).__name__, detail=str(error)[:240])
            raise
        emit("complete")
