# ModernRust & ModernTtk Shared Icon Set Specification

Every `.svg` file placed inside `spec/icons/<category>/<snake_name>.svg` in the **ModernUI** monorepo is the single source of truth for both libraries. Running `python tools/sync.py`:

1. Mirrors `spec/icons/` into `packages/modernrust/assets/icons/` (where `build.rs` compiles every SVG into `modernrust::Icon` — embedded directly in your binary with zero external files at runtime).
2. Rebuilds `packages/modernttk/modernttk/_icon_atlas.bin` (a dual-layer high-DPI binary atlas for sub-millisecond Light/Dark rendering in Python/Tkinter) whenever the SVG content hash changes.

## Design Rules (for Visual Consistency Across All Apps)

1. **Grid & ViewBox:** `viewBox="0 0 24 24"`, with `2px` optical padding (content inside `2..22`).
2. **Stroke Style:** `stroke-width="1.75"`, `stroke-linecap="round"`, `stroke-linejoin="round"`, `fill="none"` by default.
3. **Dynamic Light & Dark Mode Tokens:**
   - **`currentColor`** — primary strokes/fills, automatically recolored to the active theme's foreground (`palette.fg` or button text color).
   - **`#0067C0`** — accent strokes and subtle duotone fills (`fill="#0067C0" fill-opacity="0.14"`), automatically recolored to the active theme's `accent` (`palette.primary` or semantic `Role`).
4. **Adding New Icons:**
   - Drop any conforming 24x24 SVG into `spec/icons/<category>/<snake_name>.svg` (e.g., `spec/icons/editorial/highlighter.svg` -> `modernrust::Icon::Highlighter` / `"highlighter"`).
   - Run `python tools/sync.py` from `P:\ModernUI` (or commit directly — the git pre-commit hook runs `sync.py` automatically when installed).
   - In standalone mirrored repos (`ModernRust` / `ModernTtk`), submit icon additions via `ModernUI` so both libraries stay in sync.

## Attribution

Base vector geometry is adapted from the open-source [Lucide](https://lucide.dev) icon collection (ISC License) and restyled with ModernRust/ModernTtk Fluent duotone tokens.
