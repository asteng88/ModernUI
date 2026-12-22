# ModernUI Contributor & AI Agent Parity Rules

This monorepo contains both **ModernTtk** (`packages/modernttk`, Python/Tkinter) and **ModernRust** (`packages/modernrust`, Rust/`egui`). They are visual and ergonomic twins sharing a single design system.

## 1. Single Source of Truth (`spec/`)

**Never hand-edit generated or mirrored files:**
- `packages/modernttk/modernttk/_themes_gen.py`
- `packages/modernttk/modernttk/_icon_atlas.bin`
- `packages/modernttk/modernttk/_icon_atlas.sha256`
- `packages/modernttk/HOW_TO_ICONS.md`
- `packages/modernrust/src/themes_gen.rs`
- `packages/modernrust/assets/icons/` (all SVGs and `ICON_SPEC.md`)
- `packages/modernrust/HOW_TO_ICONS.md`

Always edit the canonical source instead:
- **Themes, roles, radii, & color math:** `spec/themes.json`
- **Icons (24x24 Fluent Duotone SVGs):** `spec/icons/<category>/<snake_name>.svg`
- **Shared icon documentation:** `docs/HOW_TO_ICONS.md` and `spec/ICON_SPEC.md`
- **Component & export parity manifest:** `spec/parity.json`

## 2. Dual-Library Parity Rule

Whenever you add, change, or fix a **widget, visual behavior, animation, or public API** in one library:
1. Mirror the equivalent change in the sibling library **in the same commit/PR**, **OR**
2. If the change is intentionally single-platform (e.g., Tkinter-specific or `egui`-specific), update `spec/parity.json` with its status (`python_only` / `rust_only` / `planned`) and a short rationale in `notes`.

## 3. Mandatory Verification Before Finishing

Run from `P:\ModernUI`:

```powershell
python tools/sync.py
python tools/sync.py --check
python tools/check_parity.py
cargo test --manifest-path packages/modernrust/Cargo.toml --all-targets
```

And run Python headless tests in `packages/modernttk`:

```powershell
cd packages/modernttk
uv run --with pillow --with pytest pytest
```
