"""Record a single scoped lifecycle transition and activate it (ADR-0033)."""
from datetime import date
from pathlib import Path

from .admin_snapshot import ActivationPending, activate_locked, snapshot_lock, validate_root
from .contracts import canonical, require, validate


def decide(root, ref, from_status, to_status, decider, day, reason, version):
    record = dict(schema="local-kb.decision.v1", ref=ref, from_status=from_status,
                  to_status=to_status, decider=decider, date=day, reason=reason)
    validate(record, "decision")
    date.fromisoformat(day)
    with snapshot_lock(root):
        catalog, _ = validate_root(root)
        rows = {row["ref"]: row for row in catalog["entries"]}
        require(ref in rows, "unknown local entry")
        require(rows[ref]["lifecycle"] == from_status, "stale from_status")
        return record_locked(root, catalog, record, version)


def record_locked(root, catalog, record, version, rollback=None):
    latest = max((int(Path(p).stem[3:]) for p in catalog["decisions"]), default=0)
    path = root / "decisions" / f"DR-{latest + 1:04d}.json"
    path.parent.mkdir(exist_ok=True)
    handle = path.open("xb")
    try:
        with handle:
            handle.write(canonical(record))
        # Reuse the exact transition, chronological and archive checks of validate.
        pointer = activate_locked(root, version)
    except ActivationPending:
        raise
    except BaseException:
        if rollback:
            rollback(path)
        else:
            path.unlink()
        raise
    return dict(status="ok", decision=path.relative_to(root).as_posix(),
                record=record, pointer=pointer)
