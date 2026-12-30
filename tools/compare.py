"""Compare freshly rendered files against exports saved from the original editor."""

import argparse
import csv
import json
import sys
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from yesno.commands import TEMPLATES, Request
from yesno.render import options_for, render


def difference(a, b):
    # Compare RGBA after decoding, ignoring unused RGB under fully transparent pixels.
    x = np.array(a.convert("RGBA"), dtype=np.int16)
    y = np.array(b.convert("RGBA"), dtype=np.int16)
    x[x[:, :, 3] == 0, :3] = 0
    y[y[:, :, 3] == 0, :3] = 0
    diff = np.abs(x - y)
    alpha = diff[:, :, 3]
    # Maximum absolute difference over black and white backgrounds.
    c = (
        x[:, :, :3].astype(np.int32) * x[:, :, 3:]
        - y[:, :, :3].astype(np.int32) * y[:, :, 3:]
    )
    visible = np.maximum(
        abs(c), abs(c - 255 * (x[:, :, 3:] - y[:, :, 3:]).astype(np.int32))
    )
    return {
        "pixels": int(alpha.size),
        "changed": int(np.count_nonzero(np.any(diff, axis=2))),
        "alpha": int(np.count_nonzero(alpha)),
        "mae": float(diff.mean()),
        "visible_mae": float(visible.mean() / 255),
        "peak": int(np.ceil(visible.max() / 255)),
    }


def compare(actual, expected):
    frames = []
    with Image.open(BytesIO(actual)) as a, Image.open(expected) as b:
        assert (a.format, a.size, a.n_frames, a.info.get("loop")) == (
            b.format,
            b.size,
            b.n_frames,
            b.info.get("loop"),
        )
        for i in range(b.n_frames):
            a.seek(i)
            b.seek(i)
            assert abs(a.info.get("duration", 0) - b.info.get("duration", 0)) < 0.001
            frames.append(difference(a, b))
    return frames


def write_report(path, report):
    if path.suffix == ".csv":
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(
                [
                    "file",
                    "frame",
                    "pixels",
                    "changed",
                    "alpha",
                    "mae",
                    "visible_mae",
                    "peak",
                ]
            )
            for name, frames in report.items():
                for i, row in enumerate(frames):
                    writer.writerow(
                        [
                            name,
                            i,
                            row["pixels"],
                            row["changed"],
                            row["alpha"],
                            f"{row['mae']:.9f}",
                            f"{row['visible_mae']:.9f}",
                            row["peak"],
                        ]
                    )
    else:
        path.write_text(json.dumps(report, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument(
        "--formats",
        nargs="+",
        choices=["gif", "png", "apng"],
        default=["gif", "png", "apng"],
    )
    parser.add_argument("--report", type=Path)
    parser.add_argument(
        "--max-visible-mae",
        type=float,
        help="Allow this much mean composited channel error per frame, on a 0–255 scale. Default: exact RGBA.",
    )
    args = parser.parse_args()
    report = {}
    cases = json.loads(
        (Path(__file__).resolve().parents[1] / "tests" / "cases.json").read_text(
            encoding="utf-8"
        )
    )
    assert [c["source"] for c in cases[:16]] == list(TEMPLATES.values())
    failed = False
    for fmt in args.formats:
        for i, case in enumerate(cases, 1):
            data = render(Request(case["source"], fmt), options_for(case["options"]))
            name = f"{i}.{fmt}"
            frames = compare(data, args.directory / name)
            report[name] = frames
            changed = sum(f["changed"] for f in frames)
            pixels = sum(f["pixels"] for f in frames)
            mean = sum(f["visible_mae"] for f in frames) / len(frames)
            worst = max(f["visible_mae"] for f in frames)
            print(
                f"{name}: {len(frames)} frames, {changed}/{pixels} different, visible MAE {mean:.6f}, worst frame {worst:.6f}",
                flush=True,
            )
            if (
                changed != 0
                if args.max_visible_mae is None
                else worst > args.max_visible_mae
            ):
                failed = True
    if args.report:
        write_report(args.report, report)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
