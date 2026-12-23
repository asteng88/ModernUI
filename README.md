# ModernUI

Unified monorepo for **ModernTtk** (Python / `tkinter` + Pillow) and **ModernRust** (Rust / `egui`), sharing one Single Source of Truth for **themes, semantic roles, color math, 784+ Fluent Duotone SVG icons, and API parity**.

## Structure

```text
ModernUI/
├── AGENTS.md                        # Parity & codegen rules for contributors and AI agents
├── spec/                            # Single Source of Truth (edit here only)
│   ├── themes.json                  # 11 themes, 8 semantic roles, radii & color-math constants
│   ├── parity.json                  # Cross-library component & export parity manifest
│   ├── ICON_SPEC.md                 # Canonical 24x24 Fluent Duotone SVG specification
│   └── icons/                       # 784+ master SVGs across 15 categories
├── tools/
│   ├── sync.py                      # Stdlib-only codegen, SVG mirror & hash-gated atlas builder
│   ├── check_parity.py              # Cross-language parity verifier (icons, themes, exports)
│   └── install_hooks.ps1            # Installs git pre-commit hook to run sync + parity checks
├── docs/
│   ├── HOW_TO_ICONS.md              # Shared icon showcase & authoring guide
│   └── screenshots/                 # Shared showcase screenshots
├── packages/
│   ├── modernttk/                   # Self-contained Python package (pyproject.toml)
│   └── modernrust/                  # Self-contained Rust crate (Cargo.toml + build.rs)
└── .github/workflows/
    └── ci.yml                       # Drift gate, parity check, Python & Rust test suites
```

## Installation in Consumer Apps

### Python (`ModernTtk`)
```bash
uv pip install "git+https://github.com/asteng88/ModernUI.git#subdirectory=packages/modernttk"
```
In `pyproject.toml`:
```toml
dependencies = [
    "modernttk @ git+https://github.com/asteng88/ModernUI.git#subdirectory=packages/modernttk",
]
```

### Rust (`ModernRust`)
In `Cargo.toml` (Cargo automatically discovers `packages/modernrust` inside the repo):
```toml
[dependencies]
egui = "0.37"
modernrust = { git = "https://github.com/asteng88/ModernUI.git" }
```

## Quick Start (Development)

### Sync Everything After Editing `spec/` or `docs/`

```powershell
python tools/sync.py
python tools/sync.py --check
python tools/check_parity.py
```

Install the git pre-commit hook once so `spec/` edits automatically regenerate both packages on commit:

```powershell
powershell -ExecutionPolicy Bypass -File tools/install_hooks.ps1
```

### Run the Showcases

```powershell
# ModernTtk (Python)
cd packages/modernttk
uv run --with pillow python demo.py
uv run --with pillow python icon_showcase.py

# ModernRust (Rust / egui)
cd packages/modernrust
cargo run --release --example showcase
cargo run --release --example icon_showcase
```

## Unified Themes (11)

`fluent_light`, `fluent_dark`, `cosmo`, `darkly`, `cyborg`, `minty`, `dracula` (`#282a36`), `obsidian_paper`, `rccp_blue`, `rccp_teal`, `rccp_fuchsia`.
