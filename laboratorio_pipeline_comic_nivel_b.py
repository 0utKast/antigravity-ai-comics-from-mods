"""Deterministic verification lab for the Level B Graphic Novel pipeline.

Audits the three bilingual Cyberpunk 2077 graphic novels (Issues #01-#03)
in read-only mode against C:\\Users\\educa\\Documents\\Mods_cyberpunk2077\\mods\\,
verifies layout invariants (14/14 unique layouts, zero consecutive repeats),
and executes a live deterministic OpenCV aspect-crop + HUD Telea inpaint +
Canny edge simulation saving telemetry into telemetria_real_coleccion_comics.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

MODS_ROOT = Path(r"C:\Users\educa\Documents\Mods_cyberpunk2077\mods")
COURSE_DIR = Path(__file__).resolve().parent
OUT_JSON = COURSE_DIR / "telemetria_real_coleccion_comics.json"

ISSUES = [
    ("01", "project_icarus", "Proyecto Ícaro / Project Icarus"),
    ("02", "dead_channel", "Canal Muerto / Dead Channel"),
    ("03", "crimson_veil", "Velo Carmesí / Crimson Veil"),
]


def project_raw_hud_box(
    crop_norm: list[float],
    slot_w: int,
    slot_h: int,
    raw_box: list[float],
    anchor: tuple[float, float] = (0.5, 0.40),
    src_w: int = 3840,
    src_h: int = 2160,
) -> list[float]:
    """Project a full-frame [x0, y0, x1, y1] HUD rectangle into post-aspect-crop panel coords."""
    x0 = max(0, min(src_w - 2, int(round(crop_norm[0] * src_w))))
    y0 = max(0, min(src_h - 2, int(round(crop_norm[1] * src_h))))
    x1 = max(x0 + 2, min(src_w, int(round(crop_norm[2] * src_w))))
    y1 = max(y0 + 2, min(src_h, int(round(crop_norm[3] * src_h))))
    rw, rh = x1 - x0, y1 - y0
    src_ar = rw / rh
    dst_ar = slot_w / slot_h
    ax, ay = anchor
    if src_ar > dst_ar:
        new_w = max(2, int(round(rh * dst_ar)))
        sx0 = max(0, min(rw - new_w, int(round((rw - new_w) * ax))))
        vx0, vy0, vw, vh = x0 + sx0, y0, new_w, rh
    elif src_ar < dst_ar:
        new_h = max(2, int(round(rw / dst_ar)))
        sy0 = max(0, min(rh - new_h, int(round((rh - new_h) * ay))))
        vx0, vy0, vw, vh = x0, y0 + sy0, rw, new_h
    else:
        vx0, vy0, vw, vh = x0, y0, rw, rh

    bx0 = max(0.0, min(1.0, (raw_box[0] * src_w - vx0) / vw))
    by0 = max(0.0, min(1.0, (raw_box[1] * src_h - vy0) / vh))
    bx1 = max(0.0, min(1.0, (raw_box[2] * src_w - vx0) / vw))
    by1 = max(0.0, min(1.0, (raw_box[3] * src_h - vy0) / vh))
    return [round(bx0, 4), round(by0, 4), round(bx1, 4), round(by1, 4)]


def run_opencv_stage_sample(sample_png: Path, erase_box: list[float] | None) -> dict:
    """Measure real OpenCV Telea inpaint + GaussianBlur + Canny edge density on a 4K raw frame."""
    img = cv2.imread(str(sample_png), cv2.IMREAD_COLOR)
    assert img is not None, f"Failed reading raw frame {sample_png}"
    h, w = img.shape[:2]
    assert (w, h) == (3840, 2160), f"Expected 3840x2160, got {w}x{h}"

    roi = img[int(h * 0.12) : int(h * 0.74), int(w * 0.18) : int(w * 0.76)]
    scaled = cv2.resize(roi, (1152, 768), interpolation=cv2.INTER_AREA)

    if erase_box:
        mask = np.zeros((scaled.shape[0], scaled.shape[1]), dtype=np.uint8)
        x0 = int(round(erase_box[0] * scaled.shape[1]))
        y0 = int(round(erase_box[1] * scaled.shape[0]))
        x1 = int(round(erase_box[2] * scaled.shape[1]))
        y1 = int(round(erase_box[3] * scaled.shape[0]))
        mask[y0:y1, x0:x1] = 255
        cleaned = cv2.inpaint(scaled, mask, inpaintRadius=7, flags=cv2.INPAINT_TELEA)
    else:
        cleaned = scaled

    gray = cv2.cvtColor(cleaned, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (3, 3), 0)
    edges = cv2.Canny(blur, 75, 190)
    edge_ratio = float(np.count_nonzero(edges)) / float(edges.size)
    return {
        "sample_frame": sample_png.name,
        "raw_resolution": [w, h],
        "sdxl_tensor_target": [scaled.shape[1], scaled.shape[0]],
        "canny_thresholds": [75, 190],
        "canny_edge_density_pct": round(edge_ratio * 100.0, 2),
    }


def audit_collection() -> dict:
    issues_data = []
    total_pages = 0
    total_panels = 0
    all_ok = True

    for num, slug, title in ISSUES:
        comic_dir = MODS_ROOT / slug / "comic"
        sb_path = comic_dir / "comic_storyboard.json"
        mod_json = json.loads((MODS_ROOT / slug / "mod.json").read_text(encoding="utf-8"))
        sb = json.loads(sb_path.read_text(encoding="utf-8"))
        pages = sb["pages"]

        consec_dups = 0
        for a, b in zip(pages, pages[1:]):
            if a["layout"] == b["layout"] and a["layout"] != "splash_full":
                consec_dups += 1

        unique_layouts = sorted({p["layout"] for p in pages})
        panels_count = sum(len(p.get("panels", [])) for p in pages)
        erased_panels = sum(1 for p in pages for pn in p.get("panels", []) if pn.get("erase_boxes"))

        outputs = {}
        for f in sorted((comic_dir / "output").glob("*.pdf")) + sorted((comic_dir / "output").glob("*.cbz")):
            outputs[f.name] = round(f.stat().st_size / (1024 * 1024), 2)

        raw_count = len(list((comic_dir / "raw_frames").glob("*.png")))
        rendered_count = len(list((comic_dir / "panels").glob("*.jpg")))

        ok = len(pages) == 38 and len(unique_layouts) == 14 and consec_dups == 0 and raw_count == rendered_count
        all_ok = all_ok and ok
        total_pages += len(pages)
        total_panels += panels_count

        issues_data.append(
            {
                "issue": num,
                "slug": slug,
                "title": title,
                "mod_version": mod_json.get("version"),
                "pages": len(pages),
                "panels": panels_count,
                "unique_layouts": len(unique_layouts),
                "consecutive_layout_repeats": consec_dups,
                "hud_inpainted_panels": erased_panels,
                "raw_4k_frames": raw_count,
                "level_b_panels": rendered_count,
                "outputs_mb": outputs,
                "audit_passed": ok,
            }
        )

    assert all_ok, "Collection storyboard or panel parity audit failed"

    proj_example = project_raw_hud_box(
        crop_norm=[0.18, 0.12, 0.76, 0.80],
        slot_w=390,
        slot_h=580,
        raw_box=[0.31, 0.16, 0.70, 0.28],
    )
    sample_png = MODS_ROOT / "dead_channel" / "comic" / "raw_frames" / "a4_ice_gate1.png"
    cv_metrics = run_opencv_stage_sample(sample_png, proj_example)

    telemetry = {
        "collection": "ARCHIVOS DE NIGHT CITY · 2077",
        "total_issues": len(issues_data),
        "total_unique_pages": total_pages,
        "total_bilingual_pages": total_pages * 2,
        "total_inked_panels": total_panels,
        "issues": issues_data,
        "hud_projection_demo": {
            "raw_4k_box": [0.31, 0.16, 0.70, 0.28],
            "projected_panel_box": proj_example,
        },
        "opencv_stage_demo": cv_metrics,
    }
    OUT_JSON.write_text(json.dumps(telemetry, ensure_ascii=False, indent=2), encoding="utf-8")
    return telemetry


def main() -> int:
    t = audit_collection()
    print(
        f"[LAB OK] issues={t['total_issues']} | pages={t['total_unique_pages']} "
        f"({t['total_bilingual_pages']} ES+EN) | panels={t['total_inked_panels']} | "
        f"canny_density={t['opencv_stage_demo']['canny_edge_density_pct']}%"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
