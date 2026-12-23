"""JSON access to the offline Python accounting and evidence functions."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/agent-bench"))

import agent_report as ux
import bench
import evidence


def call(op, data, root):
    if op == "cost":
        return {"cost": ux.cost(**data), "doc": data["doc"]}
    if op == "units":
        return ux.units(data.encode())
    if op == "useful":
        return ux.useful(**data)
    if op == "totals":
        return ux.totals(data)
    if op == "percentiles":
        return ux.percentiles(data)
    if op == "fixture":
        return bench.fixture(data)
    if op == "report":
        return dict(data, tokenizer=ux.TOKENIZER, allowlist=ux.ALLOWLIST, thresholds=ux.THRESHOLDS,
                    fixture=bench.fixture(data["task"]), **ux.summarize(data["runs"]))
    if op == "compare":
        return ux.compare(**data)
    if op == "targets":
        return ux.targets(data)
    if op == "finish":
        bench.finish(data)
        return data
    if op == "diagnose":
        return ux.diagnose(**data)
    if op == "message":
        return evidence.message(data["method"], b"{}", ux.encode(data["doc"]),
                                data["doc"], data.get("expected")).decode()
    if op == "registration":
        with evidence.directory(root / "private", create=True) as fd:
            return evidence.write(fd, "registration.json", data.encode())
    if op == "write":
        with evidence.directory(root / "private") as fd:
            with evidence.directory("1", fd, create=data["create"]) as sub:
                return evidence.write(sub, "conversation.jsonl", data["text"].encode())
    if op == "gaps":
        with evidence.directory(root / "private") as fd:
            return evidence.gaps(fd, data)
    raise KeyError(op)
