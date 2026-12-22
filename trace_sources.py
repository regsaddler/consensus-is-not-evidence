"""Trace the reported origins of a single claim. No truth or independence score."""

import argparse
import json
import re
import sys
from pathlib import Path

MAX_BYTES = 131_072
LIMIT = 128


def label(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9_-]{0,47}", value):
        raise ValueError("invalid label")
    return value


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate field")
        result[key] = value
    return result


def load(path):
    if not path.is_file() or path.is_symlink():
        raise ValueError("expected a local regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("file too large")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def mapping(value):
    if not isinstance(value, dict) or len(value) > LIMIT:
        raise ValueError("invalid mapping")
    for key in value:
        label(key)
    return value


def trace(data):
    if not isinstance(data, dict) or set(data) != {"claim", "reports", "sources"}:
        raise ValueError("expected claim, reports and sources")
    claim = label(data["claim"])
    reports, sources = mapping(data["reports"]), mapping(data["sources"])
    if not reports or not sources:
        raise ValueError("empty input")
    for parents in sources.values():
        if parents is None:
            continue
        if not isinstance(parents, list) or len(parents) > LIMIT:
            raise ValueError("invalid parents")
        if any(label(name) not in sources for name in parents):
            raise ValueError("undefined source")
        if len(set(parents)) != len(parents):
            raise ValueError("duplicate edge")

    # A diamond reaches the same origin twice. Sets preserve one origin per report.
    cache = {}
    visiting = set()

    def walk(name):
        if name in visiting:
            raise ValueError("cycle")
        if name in cache:
            return cache[name]
        visiting.add(name)
        parents = sources[name]
        roots = {name} if parents == [] else set()
        gaps = {name} if parents is None else set()
        for parent in parents or []:
            known, missing = walk(parent)
            roots.update(known)
            gaps.update(missing)
        visiting.remove(name)
        cache[name] = roots, gaps
        return cache[name]

    for source in sources:
        walk(source)
    origins = {}
    missing = {}
    for report, source in sorted(reports.items()):
        if label(source) not in sources:
            raise ValueError("unknown source")
        roots, gaps = cache[source]
        for root in sorted(roots):
            origins.setdefault(root, []).append(report)
        if gaps:
            missing[report] = sorted(gaps)

    if missing:
        status = "INCOMPLETE"
    elif len(reports) == 1:
        status = "ONE_REPORT"
    elif len(origins) == 1:
        status = "ONE_DECLARED_ROOT"
    elif any(len(users) > 1 for users in origins.values()):
        status = "SHARED_ROOTS"
    else:
        status = "DISJOINT_AS_DECLARED"
    return {"claim": claim, "reports": len(reports), "roots": origins,
            "gaps": missing, "status": status, "independence_established": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = trace(load(args.file))
    except (OSError, ValueError, RecursionError):
        parser.error("invalid lineage; check labels, references, cycles and limits")
    if args.json:
        print(json.dumps(result, sort_keys=True))
    else:
        print(f"{result['claim']} | reports: {result['reports']} | "
              f"declared roots: {len(result['roots'])} | {result['status']}")
        for root, users in sorted(result["roots"].items()):
            print(f"  {root} <- {', '.join(users)}")
        for report, gaps in result["gaps"].items():
            print(f"  {report}: origin unknown at {', '.join(gaps)}")
        print("Neither accuracy nor independence is established.")
    return 1 if result["gaps"] else 0


if __name__ == "__main__":
    sys.exit(main())
