"""Lossless FP32 model checkpoints and problem-level paired results."""
import hashlib
import itertools
import json
import os
from pathlib import Path

import numpy as np


def save_weights(directory, named_parameters, masters, step):
    """Write little-endian FP32 masters in named-parameter order, with byte offsets."""
    directory = Path(directory)
    directory.parent.mkdir(parents=True, exist_ok=True)
    temp = directory.with_name(directory.name + ".partial")
    temp.mkdir()
    tensors = {}
    digest = hashlib.sha256()
    with (temp / "weights.f32").open("wb") as dst:
        for (name, param), master in zip(named_parameters, masters, strict=True):
            assert tuple(param.shape) == tuple(master.shape)
            record = dict(offset=dst.tell(), shape=list(master.shape))
            flat = master.detach().view(-1)
            for piece in flat.split(4194304):
                chunk = piece.cpu().numpy()
                assert chunk.dtype == np.dtype("<f4")
                buf = memoryview(chunk).cast("B")
                dst.write(buf)
                digest.update(buf)
            tensors[name] = record
        size = dst.tell()
        dst.flush()
        os.fsync(dst.fileno())
    info = dict(step=step, dtype="<f4", bytes=size, sha256=digest.hexdigest(), tensors=tensors)
    (temp / "manifest.json").write_text(json.dumps(info, indent=2))
    temp.rename(directory)


def load_weights(directory):
    """Return read-only named FP32 views, after verifying the complete file."""
    directory = Path(directory)
    info = json.loads((directory / "manifest.json").read_text())
    path = directory / "weights.f32"
    with path.open("rb") as f:
        checksum = hashlib.file_digest(f, "sha256").hexdigest()
    if path.stat().st_size != info["bytes"] or checksum != info["sha256"]:
        raise ValueError(f"Checkpoint failed verification: {path}")
    return {name: np.memmap(path, dtype=info["dtype"], mode="r",
                            offset=t["offset"], shape=tuple(t["shape"]))
            for name, t in info["tensors"].items()}


def paired(fork, arms, banks, problems, directory=Path(".")):
    totals = {}
    for j, ids in enumerate(banks):
        answers = {}
        for arm in arms:
            items = json.loads((directory / f"eval-{fork}-{arm}-{j}.json").read_text())
            if [x["id"] for x in items] != ids or len(set(ids)) != len(ids):
                raise ValueError("Mismatched or duplicate problem IDs")
            answers[arm] = items
        with (directory / f"paired-{fork}-{j}.jsonl").open("w") as output:
            for k, i in enumerate(ids):
                question = problems[i]["question"]
                row = dict(fork=fork, bank=j, id=i, question=question,
                           question_sha256=hashlib.sha256(question.encode()).hexdigest(),
                           arms={arm:answers[arm][k] for arm in arms})
                output.write(json.dumps(row) + "\n")
        for a, b in itertools.combinations(arms, 2):
            counts = dict(both=0, first_only=0, second_only=0, neither=0)
            for x,y in zip(answers[a], answers[b], strict=True):
                key = (("neither","second_only"),("first_only","both"))[x["correct"]][y["correct"]]
                counts[key] += 1
            counts["sample_union"] = len(ids)-counts["neither"]
            totals[f"{j}/{a}/{b}"] = counts
    (directory / f"overlap-{fork}.json").write_text(json.dumps(totals,indent=2))
