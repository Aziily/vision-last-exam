"""Exact map grading with three cumulative diagnostics."""
import json
import sys
from pathlib import Path


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def grade(path):
    ref = json.loads(Path(__file__).with_name("gt.json").read_text())["keys"]
    invalid = dict(reward=0, level=0, valid=False)
    if path.is_symlink() or not path.is_file():
        return invalid
    try:
        with path.open("rb") as file:
            raw = file.read(65537)
        if len(raw) > 65536:
            return invalid
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    except (OSError, ValueError, RecursionError):
        return invalid
    if type(obj) is not dict or set(obj) != {"keys"}:
        return invalid
    keys = obj["keys"]
    if type(keys) is not list or len(keys) != 24:
        return invalid
    if any(type(x) is not int or not 0 <= x <= 7 for x in keys):
        return invalid
    mask = [(x == 0) == (y == 0) for x, y in zip(keys, ref)]
    used = all(mask)
    front = used and keys[:14] == ref[:14]
    complete = front and keys[14:] == ref[14:]
    return dict(valid=True, reward=int(complete), level=sum([used, front, complete]),
                level_1=used, level_2=front, level_3=complete,
                activity_correct=sum(mask),
                front_correct=sum(x == y for x, y in zip(keys[:14], ref[:14])),
                all_correct=sum(x == y for x, y in zip(keys, ref)))


if __name__ == "__main__":
    log = Path(sys.argv[2])
    log.mkdir(parents=True, exist_ok=True)
    report = grade(Path(sys.argv[1]))
    (log / "report.json").write_text(json.dumps(report) + "\n")
    (log / "reward.txt").write_text(str(report["reward"]) + "\n")
