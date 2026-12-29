"""One arm, one language, one fresh CPU process. ADR-0040, ADR-0045."""
import ctypes as ct
import hashlib
import json
from math import ceil
import os
from pathlib import Path
import platform
import sys
import time

from rerank216 import BGE, HERE, Index, REVISION, base, options, require, search, validate

PAIRED = "33511015c590e949b69f1305b7cd9fa1a1142c7a90eb6f1b8be07528ef2a70a4"


def identity():
    files = (Path(__file__), HERE / "rerank216.py", HERE / "trial216.py", HERE.parent / "v215/hybrid215.py",
             HERE.parent / "v215/model.json", HERE.parent / "v214/evaluate214.py")
    return {f.name: base.digest(f) for f in files}


def peak_mib():
    if sys.platform == "win32":
        class Memory(ct.Structure):
            _fields_ = [("cb", ct.c_uint32), ("faults", ct.c_uint32),
                        ("peak", ct.c_size_t), ("other", ct.c_size_t * 7)]
        info = Memory()
        info.cb = ct.sizeof(info)
        get = ct.windll.kernel32.GetCurrentProcess
        get.restype = ct.c_void_p
        ok = ct.windll.psapi.GetProcessMemoryInfo(ct.c_void_p(get()), ct.byref(info), info.cb)
        require(ok, "working set measurement failed")
        return round(info.peak / 2**20, 1)
    import resource
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(peak / (2**20 if sys.platform == "darwin" else 1024), 1)


def sample(fn):
    start = time.perf_counter()
    cpu = time.process_time()
    result = fn()
    return result, dict(wall_ms=round(1000 * (time.perf_counter() - start), 3),
                        cpu_ms=round(1000 * (time.process_time() - cpu), 3))


def latency(rows):
    stats = {}
    for key in ("wall_ms", "cpu_ms"):
        values = sorted(row["timing"][key] for row in rows)
        stats[key] = dict(mean=round(sum(values)/len(values), 2),
                          p50=values[ceil(len(values)*.5)-1], p95=values[ceil(len(values)*.95)-1])
    return stats


def run(args):
    validate(args)
    sources = identity()
    queries, _, _ = base.inputs(args.evidence)
    previous = base.read(args.paired, PAIRED)
    prior = previous["groups"]["summary"][args.lang]
    blocks = base.visible_body()
    index, setup = sample(lambda: Index("author", args.lang, args.e5, args.arm.startswith("hybrid")))
    bge, load = sample(lambda: BGE(args.bge) if args.bge else None)
    digest = hashlib.sha256(json.dumps((index.ids, index.texts)).encode()).hexdigest()
    require(digest == prior["index_hash"] and index.view["snapshot_id"] == previous["snapshot"],
            "different baseline")
    probe = "选择一项操作" if args.lang == "zh" else "choose one action"
    _, warmup = sample(lambda: search(index, probe, bge))
    rows = []
    for q in queries[args.lang]:
        for part in ("natural", "control"):
            text = q[part]
            row, timing = sample(lambda: search(index, text, bge))
            rows.append(dict(i=q["i"], source=q["source"], part=part, timing=timing,
                             visible=bool(list(blocks(text))), **row))
        if len(rows) % 12 == 0:
            print(args.arm, args.lang, len(rows), latency(rows), flush=True)
    require(identity() == sources, "code changed during run")
    report = dict(arm=args.arm, lang=args.lang, snapshot=previous["snapshot"], index_hash=digest,
                  sources=sources, paired=PAIRED, protocol=base.PROTOCOL, bge=REVISION if bge else None,
                  pid=os.getpid(), instance=os.getenv("LOCAL04_WORKER"),
                  tokenizer_parallelism=os.getenv("TOKENIZERS_PARALLELISM"),
                  cpu_count=os.cpu_count(), platform=platform.platform(),
                  cpu=platform.processor() or platform.machine(),
                  python=platform.python_version(), threads=3, peak_mib=peak_mib(), index=setup,
                  reranker=load, warmup=warmup, latency=latency(rows), rows=rows)
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, allow_nan=False, ensure_ascii=False)
        f.write("\n")
    print("peak MiB", report["peak_mib"], flush=True)


if __name__ == "__main__":
    parser = options()
    parser.add_argument("evidence", type=Path)
    parser.add_argument("paired", type=Path)
    parser.add_argument("output", type=Path)
    run(parser.parse_args())
