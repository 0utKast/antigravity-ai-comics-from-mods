"""Fine-grained scene scanner and 4K PNG extractor for Crimson Veil full comic.

Supports multiple 4K Bandicam master recordings via SOURCES (`V1` Prologue and
`V2` Act I + Act II + Epilogue). Each storyboard panel specifies `src` (`V1` or
`V2`, defaulting to `V2`).
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent

SOURCES: dict[str, str] = {
    "V1": r"C:\Users\educa\Documents\Bandicam\Cyberpunk2077 2026-11-26 17-10-58-448.mp4",
    "V2": r"C:\Users\educa\Documents\Bandicam\Cyberpunk2077 2026-11-26 17-34-25-935.mp4",
}


def extract_frame_4k(video: str, sec: float, out_png: Path) -> None:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-ss", f"{sec:.3f}", "-i", video,
        "-frames:v", "1", "-q:v", "1",
        str(out_png),
    ]
    subprocess.run(cmd, check=True)


def extract_from_storyboard(storyboard_path: Path, raw_dir: Path) -> None:
    data = json.loads(storyboard_path.read_text(encoding="utf-8"))
    raw_dir.mkdir(parents=True, exist_ok=True)
    frames_seen: dict[str, tuple[str, float]] = {}

    for page in data.get("pages", []):
        for panel in page.get("panels", []):
            fid = panel["frame_id"]
            src_key = str(panel.get("src", "V2"))
            ts = float(panel["ts"])
            if fid in frames_seen and (frames_seen[fid][0] != src_key or abs(frames_seen[fid][1] - ts) > 0.05):
                raise ValueError(
                    f"Frame ID '{fid}' has conflicting sources/timestamps: {frames_seen[fid]} vs {(src_key, ts)}"
                )
            frames_seen[fid] = (src_key, ts)

    for ef in data.get("extra_frames", []):
        fid = ef["frame_id"]
        src_key = str(ef.get("src", "V2"))
        ts = float(ef["ts"])
        frames_seen[fid] = (src_key, ts)

    extracted = 0
    skipped = 0
    for fid, (src_key, ts) in sorted(frames_seen.items()):
        video = SOURCES.get(src_key)
        if not video or not Path(video).is_file():
            raise FileNotFoundError(f"Missing video source '{src_key}': {video}")
        out_png = raw_dir / f"{fid}.png"
        if out_png.exists() and out_png.stat().st_size > 100_000:
            skipped += 1
            continue
        extract_frame_4k(video, ts, out_png)
        extracted += 1
        if extracted % 15 == 0:
            print(f"[extract] extracted {extracted} new 4K PNGs...")

    print(f"[extract] Done. total={len(frames_seen)}, extracted={extracted}, skipped={skipped} -> {raw_dir}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["storyboard"], default="storyboard")
    ap.add_argument("--storyboard", type=Path, default=OUT_DIR / "comic_storyboard.json")
    ap.add_argument("--raw-dir", type=Path, default=OUT_DIR / "raw_frames")
    args = ap.parse_args()
    extract_from_storyboard(args.storyboard, args.raw_dir)


if __name__ == "__main__":
    main()
