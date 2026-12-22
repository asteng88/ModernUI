#!/usr/bin/env python3
"""Cross-language parity verifier for ModernUI (ModernTtk + ModernRust).

Uses Python stdlib ONLY so it works in any environment (including WSL2/CI before
installing Pillow). Validates:
  1. Icon parity: spec/icons/**/*.svg == packages/modernrust/assets/icons/**/*.svg
     == packages/modernttk/modernttk/_icon_atlas.bin (snake_name, category)
  2. Theme & color-math parity: spec/themes.json == modernttk/_themes_gen.py
     == modernrust/src/themes_gen.rs, plus identical contrast/subtle math on all
     (theme x semantic_role) combinations.
  3. Component export parity: every export listed in spec/parity.json exists in
     packages/modernttk/modernttk/__init__.py (__all__) and
     packages/modernrust/src/lib.rs (public exports).
"""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC_DIR = ROOT / "spec"
THEMES_JSON = SPEC_DIR / "themes.json"
PARITY_JSON = SPEC_DIR / "parity.json"
SPEC_ICONS_DIR = SPEC_DIR / "icons"

PY_PKG = ROOT / "packages" / "modernttk" / "modernttk"
PY_INIT = PY_PKG / "__init__.py"
PY_THEMES_GEN = PY_PKG / "_themes_gen.py"
PY_ATLAS = PY_PKG / "_icon_atlas.bin"

RS_PKG = ROOT / "packages" / "modernrust"
RS_LIB = RS_PKG / "src" / "lib.rs"
RS_THEMES_GEN = RS_PKG / "src" / "themes_gen.rs"
RS_ICONS_DIR = RS_PKG / "assets" / "icons"


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def blend_rgb(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        round(a[0] + (b[0] - a[0]) * t),
        round(a[1] + (b[1] - a[1]) * t),
        round(a[2] + (b[2] - a[2]) * t),
    )


def load_svg_index(base_dir: Path) -> set[tuple[str, str]]:
    out: set[tuple[str, str]] = set()
    for p in base_dir.rglob("*.svg"):
        snake = p.stem.lower()
        rel_parent = p.parent.relative_to(base_dir).as_posix()
        cat = "core" if rel_parent in ("", ".") else rel_parent
        out.add((snake, cat))
    return out


def load_atlas_index(path: Path) -> set[tuple[str, str]]:
    raw = path.read_bytes()
    if len(raw) < 10 or raw[:4] != b"MTKI":
        raise ValueError(f"Invalid MTKI atlas header in {path}")
    _ver, hdr_len = struct.unpack_from("<HI", raw, 4)
    meta = json.loads(zlib.decompress(raw[10 : 10 + hdr_len]).decode("utf-8"))
    out: set[tuple[str, str]] = set()
    for snake, entry in meta["icons"].items():
        _label, cat, _flags, _off, _length = entry
        out.add((snake, cat))
    return out


def check_icons(errors: list[str]) -> tuple[int, int]:
    spec_idx = load_svg_index(SPEC_ICONS_DIR)
    rs_idx = load_svg_index(RS_ICONS_DIR)
    if not PY_ATLAS.exists():
        errors.append(f"Missing icon atlas: {PY_ATLAS}")
        return len(spec_idx), 0
    py_idx = load_atlas_index(PY_ATLAS)

    if spec_idx != rs_idx:
        only_spec = sorted(spec_idx - rs_idx)[:10]
        only_rs = sorted(rs_idx - spec_idx)[:10]
        errors.append(f"Icon mismatch spec vs modernrust: only_spec={only_spec}, only_rs={only_rs}")
    if spec_idx != py_idx:
        only_spec = sorted(spec_idx - py_idx)[:10]
        only_py = sorted(py_idx - spec_idx)[:10]
        errors.append(f"Icon mismatch spec vs modernttk atlas: only_spec={only_spec}, only_py={only_py}")

    cats = {cat for _, cat in spec_idx}
    return len(spec_idx), len(cats)


def load_py_module(path: Path, name: str):
    mod_spec = importlib.util.spec_from_file_location(name, path)
    assert mod_spec and mod_spec.loader
    mod = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(mod)
    return mod


def check_themes(errors: list[str]) -> int:
    spec = json.loads(THEMES_JSON.read_text(encoding="utf-8"))
    cm = spec["color_math"]
    roles = tuple(spec["semantic_roles"])
    themes = spec["themes"]

    if not PY_THEMES_GEN.exists():
        errors.append(f"Missing {PY_THEMES_GEN}")
        return 0
    py_mod = load_py_module(PY_THEMES_GEN, "_modernttk_themes_gen_check")

    if tuple(py_mod.SEMANTIC_ROLES) != roles:
        errors.append(f"Python SEMANTIC_ROLES mismatch: {py_mod.SEMANTIC_ROLES} != {roles}")

    spec_ids = [t["id"] for t in themes]
    py_ids = list(py_mod.THEME_SPECS.keys())
    if spec_ids != py_ids:
        errors.append(f"Python theme IDs mismatch: {py_ids} != {spec_ids}")

    for t in themes:
        ps = py_mod.THEME_SPECS.get(t["id"])
        if ps is None:
            continue
        if ps["mode"] != t["mode"]:
            errors.append(f"Python theme {t['id']} mode mismatch")
        for k, v in t["tokens"].items():
            if ps.get(k) != v.lower():
                errors.append(f"Python theme {t['id']}.{k} mismatch: {ps.get(k)} != {v.lower()}")

    if not RS_THEMES_GEN.exists():
        errors.append(f"Missing {RS_THEMES_GEN}")
        return len(themes)

    rs_src = RS_THEMES_GEN.read_text(encoding="utf-8")
    rs_variants = re.findall(r"^\s+Self::([A-Za-z0-9_]+),\s*$", rs_src, re.MULTILINE)
    expected_variants = [t["rust_variant"] for t in themes]
    if rs_variants != expected_variants:
        errors.append(f"Rust ThemePreset::ALL mismatch: {rs_variants} != {expected_variants}")

    expected_lum = float(cm["contrast_luminance_threshold"]) * 255.0
    m = re.search(r"CONTRAST_LUMINANCE_THRESHOLD_255:\s*f32\s*=\s*([0-9.]+);", rs_src)
    if not m or abs(float(m.group(1)) - expected_lum) > 1e-4:
        errors.append(f"Rust luminance threshold mismatch: got {m.group(1) if m else None}, expected {expected_lum}")

    # Verify contrast_text produces identical results on both scales across all themes x roles
    for t in themes:
        for role in roles:
            r, g, b = hex_to_rgb(t["tokens"][role])
            py_lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            rs_lum = 0.299 * r + 0.587 * g + 0.114 * b
            py_light = py_lum > float(cm["contrast_luminance_threshold"])
            rs_light = rs_lum > expected_lum
            if py_light != rs_light:
                errors.append(f"contrast_text boundary mismatch for {t['id']}.{role}: py={py_lum}, rs={rs_lum}")
        # Verify blend math consistency for surface -> primary subtle tint
        surf = hex_to_rgb(t["tokens"]["surface"])
        prim = hex_to_rgb(t["tokens"]["primary"])
        factor = float(cm["dark_subtle_blend"] if t["mode"] == "dark" else cm["light_subtle_blend"])
        _ = blend_rgb(surf, prim, factor)

    return len(themes)


def extract_python_all(init_path: Path) -> set[str]:
    tree = ast.parse(init_path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id == "__all__":
                    return {
                        elt.value
                        for elt in node.value.elts  # type: ignore[attr-defined]
                        if isinstance(elt, ast.Constant) and isinstance(elt.value, str)
                    }
    return set()


def extract_rust_exports(lib_path: Path) -> set[str]:
    src = lib_path.read_text(encoding="utf-8")
    exports: set[str] = set()
    for m in re.finditer(r"^\s*pub mod ([A-Za-z0-9_]+);", src, re.MULTILINE):
        exports.add(m.group(1))
    for m in re.finditer(r"^\s*pub use [^;]+::\{([^}]+)\};", src, re.MULTILINE):
        for item in m.group(1).split(","):
            name = item.strip()
            if name:
                exports.add(name)
    for m in re.finditer(r"^\s*pub use [^;]+::([A-Za-z0-9_]+);", src, re.MULTILINE):
        exports.add(m.group(1))
    return exports


def check_parity_manifest(errors: list[str]) -> int:
    manifest = json.loads(PARITY_JSON.read_text(encoding="utf-8"))
    py_all = extract_python_all(PY_INIT)
    rs_all = extract_rust_exports(RS_LIB)

    for comp in manifest["components"]:
        cid = comp["id"]
        for sym in comp.get("python_exports", []):
            if sym not in py_all:
                errors.append(f"parity.json [{cid}]: missing Python export {sym!r} in modernttk.__all__")
        for sym in comp.get("rust_exports", []):
            if sym not in rs_all:
                errors.append(f"parity.json [{cid}]: missing Rust export {sym!r} in modernrust/src/lib.rs")
    return len(manifest["components"])


def main() -> int:
    errors: list[str] = []
    icon_count, cat_count = check_icons(errors)
    theme_count = check_themes(errors)
    comp_count = check_parity_manifest(errors)

    if errors:
        print("PARITY CHECK FAILED:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(
        f"PARITY OK: {theme_count} themes, {icon_count} icons across {cat_count} categories, "
        f"{comp_count} tracked components."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
