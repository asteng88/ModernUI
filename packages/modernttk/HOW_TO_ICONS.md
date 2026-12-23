# ModernTtk & ModernRust — Icon Showcase & Custom Icon How-To Guide

Both **ModernTtk** (Python / Tkinter) and **ModernRust** (Rust / `egui`) share an embedded library of **784 high-DPI Fluent Duotone icons** across **15 categories**. Every icon automatically adapts to **Dark Mode** and **Light Mode** with sub-millisecond rendering and zero external runtime dependencies.

> **Single Source of Truth:** Both libraries are maintained together in **`P:\ModernUI`**, where `spec/icons/` holds the canonical SVGs. Running `python tools/sync.py` automatically updates both `packages/modernrust/assets/icons/` and `packages/modernttk/modernttk/_icon_atlas.bin`.

---

## 1. How to Start the Applications

### Start the ModernTtk Icon Showcase (Python)

From the **ModernUI** monorepo (`P:\ModernUI`):

```powershell
cd P:\ModernUI\packages\modernttk
uv run --with pillow python icon_showcase.py
```

*(Or inside a standalone `ModernTtk` checkout with an activated venv: `python icon_showcase.py`.)*

To launch the full **ModernTtk Widget Demo** (`demo.py`):

```powershell
cd P:\ModernUI\packages\modernttk
uv run --with pillow python demo.py
```

---

### Start the ModernRust Icon Showcase (Rust / `egui`)

From the **ModernUI** monorepo (`P:\ModernUI`):

```powershell
cd P:\ModernUI\packages\modernrust
cargo run --release --example icon_showcase
```

To launch the full **ModernRust Widget Showcase** (`examples/showcase.rs`):

```powershell
cd P:\ModernUI\packages\modernrust
cargo run --release --example showcase
```

> **Tip:** Always pass `--release` for Rust GUI examples — first compile takes ~15–60 s, and subsequent launches start in under a second at locked 60–120+ FPS.

---

## 2. Step-by-Step: Using the Icon Showcase

The showcase lets you visually browse, filter, preview in Light/Dark mode, and copy exact icon names for your code.

![Annotated ModernTtk Icon Showcase](docs/screenshots/icon_showcase_annotated.png)

### Walkthrough

| Step | Control | What It Does |
| :---: | :--- | :--- |
| **1** | **Dark / Light Mode Switch** | Click the toggle in the top-right corner to flip the entire window and all 784 icons instantly between **Fluent Dark** and **Fluent Light** mode. |
| **2** | **Size Selector & Duotone Toggle** | Switch preview size between **`16`**, **`24`**, **`32`**, and **`48` px** to verify crispness at toolbar or card scale. Toggle **Duotone** on/off to compare accented vs. monochrome icons. |
| **3** | **Live Search Bar** | Type any keyword (e.g., `git`, `cloud`, `play`, `shield`, `chart`, `mail`) to filter icons in real time by name, label, or category. Click **`✕`** to clear. |
| **4** | **15 Category Pills** | Click any category (`All`, `Actions`, `Commerce`, `Communication`, `Core`, `Data`, `Developer`, `Devices`, `Editorial`, `Files`, `Media`, `Navigation`, `Status`, `Time`, `Users`, `Weather`) to narrow down the grid. |
| **5** | **Clickable Virtualized Grid** | Scroll smoothly through all matching icons. **Click any tile** to copy its exact code name directly to your clipboard (`git_branch` in ModernTtk, `Icon::GitBranch` in ModernRust). |
| **6** | **Copy-Ready Usage Bar** | Displays the selected icon's name, category, and a ready-to-paste usage snippet. |

### Instant Light Mode View

Flipping switch **①** transitions every surface, border, label, and icon accent to **Fluent Light Mode**:

![ModernTtk Icon Showcase in Light Mode](docs/screenshots/icon_showcase_light.png)

---

## 3. Dark Mode & Light Mode Rendering + Code Usage

Every icon uses two theme-reactive color tokens so you **never** need separate Light and Dark icon files:

- **`currentColor`** → automatically becomes dark charcoal (`#1A1A1A`) in Light Mode and crisp white (`#F5F5F5`) in Dark Mode.
- **`#0067C0`** → automatically becomes Fluent Cobalt (`#0067C0`) in Light Mode and luminous Sky (`#4CC2FF`) in Dark Mode (or any semantic role color).

![Dark Mode vs Light Mode Icon Comparison](docs/screenshots/icon_dark_light_comparison.png)

### Using Icons in ModernTtk (Python)

```python
import modernttk as mtk

p = mtk.ThemeManager.instance().palette

# 1. Standalone high-DPI icon PhotoImage (adapts to Dark & Light mode)
img = mtk.icon("git_branch", size=24, color=p.fg, accent=p.primary)

# 2. Inside buttons, entries, and tabs by exact snake_case name
btn = mtk.Button(root, text="Deploy", icon="rocket", bootstyle="primary")
entry = mtk.Entry(root, placeholder="Search...", prefix_icon="search", suffix_icon="close")

# 3. Switch globally between Duotone (default) and Monochrome icons at runtime
mtk.set_icon_style("mono")       # or "duotone"
mtk.use_duotone_icons(True)      # convenience boolean toggle

# 4. Query available icons or categories programmatically
all_media = mtk.list_icons(category="media")
matches = mtk.list_icons(query="cloud")
```

### Using Icons in ModernRust (Rust / `egui`)

```rust
use modernrust::{icons, modern_button, ButtonVariant, Icon, IconStyle, Role};

// 1. Inside a semantic Fluent button
modern_button(ui, &palette, "Deploy", Role::Primary, ButtonVariant::Filled, Some(Icon::Rocket));

// 2. Draw directly on any egui Painter (Dark/Light reactive + GPU cached)
icons::draw(ui.painter(), rect, Icon::GitBranch, palette.fg, palette.primary);

// 3. Switch globally between Duotone (default) and Monochrome icons at runtime
modernrust::set_icon_style(IconStyle::Mono); // or IconStyle::Duotone
modernrust::use_duotone_icons(true);

// 4. Look up an icon dynamically by snake_name or PascalCase
if let Some(ic) = Icon::from_name("cloud_upload") {
    icons::widget(ui, ic, 24.0, palette.fg, palette.primary);
}
```

---

## 4. Step-by-Step: Adding New Icons

Both libraries share **one single canonical SVG folder** (`P:\ModernUI\spec\icons\`). Adding an icon takes 4 quick steps:

![How to Add New Icons Workflow](docs/screenshots/add_icon_workflow.png)

### Step 1 — Create a `24×24` Fluent Duotone SVG

Create a clean `.svg` file using `viewBox="0 0 24 24"`, `stroke-width="1.75"`, `currentColor` for primary strokes, and optional `#0067C0` for accent strokes or subtle duotone fills (`fill-opacity="0.14"`):

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none"
     stroke="currentColor" stroke-width="1.75"
     stroke-linecap="round" stroke-linejoin="round">
  <!-- Primary body with subtle duotone wash -->
  <rect x="3" y="4" width="18" height="14" rx="2" fill="#0067C0" fill-opacity="0.14"/>
  <!-- Accent detail stroke -->
  <path d="M8 20h8" stroke="#0067C0"/>
</svg>
```

> **Naming Rule:** Use lowercase **`snake_case`** for the filename.
> Example: `live_switcher.svg` automatically becomes:
> - **ModernTtk:** `"live_switcher"`
> - **ModernRust:** `Icon::LiveSwitcher` (and `Icon::from_name("live_switcher")`)

### Step 2 — Drop the SVG into `spec\icons\<category>\`

Save your file into any subfolder under `P:\ModernUI\spec\icons\`:

```text
P:\ModernUI\spec\icons\
├── actions\
├── commerce\
├── communication\
├── core\
├── data\
├── developer\
├── devices\
├── editorial\
├── files\
├── media\          <-- e.g. drop live_switcher.svg here!
├── navigation\
├── status\
├── time\
├── users\
└── weather\
```

*(You can also create a brand-new category folder, e.g. `spec\icons\broadcast\`, and both showcases will automatically pick up the new category!)*

### Step 3 — Run the One-Command Monorepo Sync

```powershell
cd P:\ModernUI
python tools\sync.py
```

What happens automatically:
1. Mirrors `spec\icons\` → `packages\modernrust\assets\icons\`.
2. Rebuilds `ModernRust` via `build.rs` and runs `build_ttk_atlas` (`resvg` + `tiny-skia`) at crisp `64×64` subpixel anti-aliased resolution.
3. Compresses all multi-layer masks into `packages\modernttk\modernttk\_icon_atlas.bin` and updates `_icon_atlas.sha256`.
4. Syncs shared documentation (`HOW_TO_ICONS.md` and `ICON_SPEC.md`).

*(If you run `powershell -ExecutionPolicy Bypass -File tools\install_hooks.ps1`, the git pre-commit hook runs `tools\sync.py` and `tools\check_parity.py` automatically whenever `spec\` changes!)*

### Step 4 — Verify in Both Libraries

```powershell
# Verify parity across Python and Rust
cd P:\ModernUI
python tools\sync.py --check
python tools\check_parity.py

# Verify in ModernTtk
cd P:\ModernUI\packages\modernttk
uv run --with pillow python icon_showcase.py

# Verify in ModernRust (and run unit tests across every SVG)
cd P:\ModernUI\packages\modernrust
cargo test --all-targets
cargo run --release --example icon_showcase
```

---

## 5. Built-In Categories Reference (784 Icons)

| Category | Count | Examples |
| :--- | :---: | :--- |
| `core` | 91 | `home`, `save`, `settings`, `search`, `dashboard`, `panel_left`, `maximize`, `power` |
| `media` | 82 | `play`, `pause`, `stop`, `volume`, `mic`, `camera`, `video`, `radio_tower`, `palette`, `clapperboard` |
| `actions` | 78 | `pencil`, `archive`, `clipboard_check`, `crop`, `bookmark`, `share`, `sort_asc`, `qr_code` |
| `devices` | 58 | `monitor`, `laptop`, `smartphone`, `wifi`, `bluetooth`, `ethernet_port`, `battery_charging`, `hdmi_port` |
| `developer` | 58 | `terminal`, `git_branch`, `git_pull_request`, `bug`, `cpu`, `container`, `webhook`, `bot`, `rocket` |
| `files` | 57 | `file_code`, `file_json`, `excel_export`, `folder_open`, `folder_tree`, `book`, `notebook`, `receipt` |
| `editorial` | 56 | `bold`, `italic`, `heading_1`, `bullets`, `checklist`, `format_painter`, `spell_check`, `table_properties` |
| `navigation` | 50 | `arrow_up`, `chevrons_right`, `compass`, `map_pin`, `route`, `crosshair`, `move`, `focus` |
| `data` | 50 | `database`, `server`, `cloud_upload`, `bar_chart`, `line_chart`, `pie_chart`, `gauge`, `activity`, `workflow` |
| `communication` | 44 | `mail`, `inbox`, `message_square`, `bell_ring`, `megaphone`, `phone_call`, `globe`, `rss` |
| `users` | 40 | `user`, `users`, `shield_check`, `lock_open`, `key_round`, `fingerprint`, `eye`, `crown`, `award` |
| `commerce` | 34 | `dollar_sign`, `credit_card`, `wallet`, `shopping_cart`, `store`, `truck`, `briefcase`, `scale` |
| `status` | 32 | `alert_circle`, `help_circle`, `ban`, `loader_circle`, `square`, `triangle`, `diamond`, `heart_pulse` |
| `weather` | 28 | `sunrise`, `cloud_rain`, `snowflake`, `wind`, `thermometer`, `flame`, `zap`, `leaf`, `earth` |
| `time` | 26 | `clock_alert`, `alarm_clock`, `timer`, `hourglass`, `calendar_days`, `calendar_check`, `target` |
