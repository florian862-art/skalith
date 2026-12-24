# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2026 florian862-art and skalith contributors
"""CLI and library verifier for `.basalt` PAIR1 v8 model packs."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

from .basalt_reader import BasaltPackReader
from .constants import is_pair1_type, pair1_expert_blob_bytes, pair1_type_info

_LOCAL_PATH_RE = re.compile(r"(?:/home/|/Users/|/mnt/|/run/media/|[A-Za-z]:\\)")


def _check_release_meta(meta: dict[str, Any]) -> list[str]:
    """Generic pre-release hygiene checks for `.basalt` `meta` JSON."""
    errs: list[str] = []
    if meta.get("local_only"):
        errs.append("meta.local_only is set; clear before publishing")
    lic = meta.get("license")
    if not lic:
        errs.append("meta.license is missing or empty")

    def _walk(obj: Any, path: str) -> None:
        if isinstance(obj, str):
            if _LOCAL_PATH_RE.search(obj):
                errs.append(f"meta contains local filesystem path at {path}")
        elif isinstance(obj, dict):
            for k, v in obj.items():
                _walk(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for idx, v in enumerate(obj):
                _walk(v, f"{path}[{idx}]")

    _walk(meta, "meta")
    return errs


def verify_basalt_pack(
    path: str | Path,
    *,
    check_sha256: bool = False,
    check_release_meta: bool = False,
    sample_tensors: int = 4,
    n_embd: int | None = None,
    n_ff: int | None = None,
) -> dict[str, Any]:
    """Verify structure, alignment, PAIR1 type IDs, exhaustive scale finiteness, and sampled dequantization."""
    pack_path = Path(path)
    try:
        reader = BasaltPackReader(pack_path)
    except (OSError, ValueError) as exc:
        return {
            "ok": False,
            "file": pack_path.name,
            "errors": [str(exc)],
        }

    errors: list[str] = []

    # 1. Check non-overlapping section spans per part
    by_part: dict[int, list[tuple[int, int, str]]] = {}
    for sec in reader.sections.values():
        by_part.setdefault(sec.part, []).append((sec.offset, sec.offset + sec.size, sec.name))
    for part_idx, spans in by_part.items():
        spans.sort()
        for i in range(1, len(spans)):
            prev_end = spans[i - 1][1]
            cur_start = spans[i][0]
            if cur_start < prev_end:
                errors.append(
                    f"Overlapping sections in part {part_idx}: {spans[i - 1][2]!r} and {spans[i][2]!r}"
                )

    # 2. Optional full section SHA-256 verification
    sha_checked: list[str] = []
    if check_sha256:
        for sec_name in sorted(reader.sections):
            ok = reader.verify_section_sha256(sec_name)
            sha_checked.append(sec_name)
            if not ok:
                errors.append(f"SHA-256 mismatch in section {sec_name!r}")

    # 2b. Optional release metadata hygiene check (no local_only, no local paths, license present)
    if check_release_meta:
        errors.extend(_check_release_meta(reader.meta))

    # 3. Verify dense PAIR1 tensors in `stq` (exhaustive finite suh/svh + sampled dequant)
    dense_tensors = {}
    try:
        dense_tensors = reader.list_dense_pair1_tensors()
    except ValueError as exc:
        errors.append(str(exc))

    dense_types: dict[int, int] = {}
    dense_scales_checked = 0
    dense_sampled = 0
    if dense_tensors:
        if "stq" not in reader.sections:
            errors.append("Dense PAIR1 tensors declared in meta, but section 'stq' is missing")
        else:
            stq_size = reader.sections["stq"].size
            for idx, (name, dt) in enumerate(sorted(dense_tensors.items())):
                dense_types[dt.type_id] = dense_types.get(dt.type_id, 0) + 1
                if dt.offset + dt.size > stq_size:
                    errors.append(f"Dense tensor {name!r} extends past 'stq' section")
                    continue
                suh, svh = reader.read_dense_scales(name)
                dense_scales_checked += 1
                if not (np.isfinite(suh).all() and np.isfinite(svh).all()):
                    errors.append(f"Dense tensor {name!r} has non-finite suh/svh scales")
                    continue
                if idx < sample_tensors:
                    w = reader.dequant_dense_tensor(name)
                    if not np.isfinite(w).all():
                        errors.append(f"Dense tensor {name!r} dequantized with non-finite values")
                    dense_sampled += 1

    # 4. Verify MoE PAIR1 experts in `experts` / `experts.layout` (exhaustive finite suh/svh + sampled dequant)
    expert_types: dict[int, int] = {}
    pair1_expert_count = 0
    expert_scales_checked = 0
    expert_sampled = 0
    layout = None
    try:
        layout = reader.expert_layout
    except ValueError as exc:
        errors.append(str(exc))

    if layout is not None:
        if "experts" not in reader.sections:
            errors.append("Section 'experts.layout' present, but section 'experts' is missing")
        else:
            exp_sec_size = reader.sections["experts"].size
            if layout.total_bytes > exp_sec_size:
                errors.append(
                    f"experts.layout total size {layout.total_bytes} exceeds 'experts' section size {exp_sec_size}"
                )
            geo = (n_embd, n_ff) if (n_embd is not None and n_ff is not None) else reader.expert_geometry()
            for key in sorted(layout.experts):
                ref = layout.experts[key]
                if ref.offset + ref.size > exp_sec_size:
                    errors.append(f"Expert {key} extends past 'experts' section")
                    continue
                if is_pair1_type(ref.gu_type) and is_pair1_type(ref.d_type) and is_pair1_type(ref.up_type):
                    pair1_expert_count += 1
                    for tid in (ref.gu_type, ref.up_type, ref.d_type):
                        expert_types[tid] = expert_types.get(tid, 0) + 1
                    if geo is not None:
                        expected = pair1_expert_blob_bytes(geo[0], geo[1], ref.gu_type, ref.d_type, ref.up_type)
                        if ref.size != expected:
                            errors.append(f"Expert {key} blob size {ref.size} != expected {expected}")
                            continue
                        scales = reader.read_expert_scales(ref.layer, ref.expert, n_embd=geo[0], n_ff=geo[1])
                        expert_scales_checked += 1
                        if not np.isfinite(scales).all():
                            errors.append(f"Expert {key} has non-finite suh/svh scales")
                            continue
                        if expert_sampled < sample_tensors:
                            mats = reader.dequant_expert(ref.layer, ref.expert, n_embd=geo[0], n_ff=geo[1])
                            for proj, mat in mats.items():
                                if not np.isfinite(mat).all():
                                    errors.append(f"Expert {key}.{proj} dequantized with non-finite values")
                            expert_sampled += 1

    rate_summary = {}
    for tid in sorted(set(dense_types) | set(expert_types)):
        info = pair1_type_info(tid)
        rate_summary[str(tid)] = {
            "group": info.group,
            "rate_n": info.rate_n,
            "window": info.window,
            "bpw": info.bpw,
            "dense_count": dense_types.get(tid, 0),
            "expert_proj_count": expert_types.get(tid, 0),
        }

    return {
        "ok": len(errors) == 0,
        "file": reader.path.name,
        "version": reader.version,
        "parts": len(reader.part_paths),
        "pack_bytes": reader.pack_bytes,
        "sections": sorted(reader.sections.keys()),
        "sha256_checked": sha_checked,
        "dense_pair1_tensors": len(dense_tensors),
        "dense_scales_checked": dense_scales_checked,
        "dense_sampled": dense_sampled,
        "moe_pair1_experts": pair1_expert_count,
        "expert_scales_checked": expert_scales_checked,
        "expert_sampled": expert_sampled,
        "pair1_types": rate_summary,
        "errors": errors,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify a .basalt PAIR1 v8 model pack.")
    parser.add_argument("pack", type=Path, help="Path to .basalt (or part 1 NAME-01.basalt)")
    parser.add_argument("--check-sha256", action="store_true", help="Verify SHA-256 of every section")
    parser.add_argument(
        "--check-release-meta",
        action="store_true",
        help="Verify release metadata hygiene (no local_only flag, no local paths, license present)",
    )
    parser.add_argument("--sample-tensors", type=int, default=4, help="Number of PAIR1 tensors/experts to dequant-check")
    parser.add_argument("--n-embd", type=int, default=None, help="Override MoE hidden size E if omitted in meta")
    parser.add_argument("--n-ff", type=int, default=None, help="Override MoE expert intermediate size F if omitted in meta")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary")
    args = parser.parse_args(argv)

    report = verify_basalt_pack(
        args.pack,
        check_sha256=args.check_sha256,
        check_release_meta=args.check_release_meta,
        sample_tensors=args.sample_tensors,
        n_embd=args.n_embd,
        n_ff=args.n_ff,
    )
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        status = "PASS" if report["ok"] else "FAIL"
        if "version" in report:
            print(
                f"[{status}] {report['file']} (v{report['version']}, {report['parts']} part(s), "
                f"{report['pack_bytes']:,} bytes, dense_pair1={report['dense_pair1_tensors']}, "
                f"moe_pair1={report['moe_pair1_experts']})"
            )
        else:
            print(f"[{status}] {report['file']}")
        for err in report["errors"]:
            print(f"  ERROR: {err}", file=sys.stderr)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
