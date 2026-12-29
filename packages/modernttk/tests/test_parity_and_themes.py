"""Headless unit tests for ModernTtk themes, color math, and embedded icon atlas."""

from __future__ import annotations

import modernttk as mtk
from modernttk.utils import contrast_text_color, hex_to_rgb


def test_builtin_themes_complete_and_valid() -> None:
    expected = {
        "fluent_light",
        "fluent_dark",
        "cosmo",
        "darkly",
        "cyborg",
        "minty",
        "dracula",
        "obsidian_paper",
        "rccp_blue",
        "rccp_teal",
        "rccp_fuchsia",
    }
    assert set(mtk.BUILTIN_THEMES.keys()) == expected
    assert mtk.BUILTIN_THEMES["dracula"].bg == "#282a36"
    assert mtk.BUILTIN_THEMES["obsidian_paper"].mode == "dark"

    for name, palette in mtk.BUILTIN_THEMES.items():
        assert palette.name == name
        assert palette.mode in ("light", "dark")
        for role in mtk.SEMANTIC_ROLES:
            color = palette.role_color(role)
            text = palette.role_text(role)
            assert color.startswith("#") and len(color) == 7
            assert text.startswith("#") and len(text) == 7
            assert text != color
            _ = palette.role_hover(role)
            _ = palette.role_active(role)
            _ = palette.role_subtle_bg(role)


def test_theme_palette_round_trip() -> None:
    p = mtk.BUILTIN_THEMES["obsidian_paper"]
    rebuilt = mtk.ThemePalette.from_dict(p.to_dict())
    assert rebuilt == p


def test_contrast_text_color_boundaries() -> None:
    assert contrast_text_color("#000000") == "#ffffff"
    assert contrast_text_color("#ffffff") == "#0f172a"
    r, g, b = hex_to_rgb(mtk.BUILTIN_THEMES["fluent_light"].primary)
    assert contrast_text_color(f"#{r:02x}{g:02x}{b:02x}") == "#ffffff"


def test_embedded_icon_atlas_populated() -> None:
    assert len(mtk.AVAILABLE_ICONS) >= 784
    assert len(mtk.ICON_CATEGORIES) >= 15
    assert "git_branch" in mtk.AVAILABLE_ICONS
    assert "rocket" in mtk.AVAILABLE_ICONS
    assert mtk.icon_category("git_branch") == "developer"
    assert mtk.icon_label("git_branch") == "Git Branch"


def test_icon_style_duotone_and_mono_toggle() -> None:
    assert mtk.ICON_STYLES == ("duotone", "mono")
    assert mtk.get_icon_style() == "duotone"
    notified: list[str] = []
    tm = mtk.ThemeManager.instance()
    cb = lambda p: notified.append(p.name)
    tm.subscribe(cb)
    try:
        assert mtk.set_icon_style("mono") == "mono"
        assert mtk.get_icon_style() == "mono"
        assert len(notified) == 1
        assert mtk.use_duotone_icons(True) == "duotone"
        assert mtk.get_icon_style() == "duotone"
        assert len(notified) == 2
        assert mtk.use_duotone_icons(False) == "mono"
        assert mtk.set_icon_style("fluent") == "duotone"
    finally:
        tm.unsubscribe(cb)
        mtk.set_icon_style("duotone")


def test_pulsing_button_exports_and_pillow_renderer() -> None:
    from modernttk.utils import _render_pulsing_rect_pil

    assert mtk.PulsingButton is mtk.ModernPulsingButton
    assert issubclass(mtk.PulsingButton, mtk.Button)

    p = mtk.BUILTIN_THEMES["fluent_light"]
    img_pulsing = _render_pulsing_rect_pil(
        180,
        46,
        5,
        8,
        p.role_subtle_bg("success"),
        p.role_color("success"),
        18,
        p.surface,
        p.role_color("success"),
        12,
        False,
    )
    img_calm = _render_pulsing_rect_pil(
        180,
        46,
        5,
        8,
        p.surface,
        p.primary,
        12,
        p.surface,
        None,
        -1,
        False,
    )
    assert img_pulsing.size == (180, 46)
    assert img_calm.size == (180, 46)
    # Outer halo ring pixels must differ from calm background
    assert img_pulsing.tobytes() != img_calm.tobytes()

    # Exercise live Tk widget lifecycle when a display is available
    import tkinter as tk

    try:
        root = tk.Tk()
        root.withdraw()
    except tk.TclError:
        return
    try:
        btn = mtk.PulsingButton(
            root,
            text="Validate & Commit to DB",
            bootstyle="success-outline",
            icon="circle_check",
            state="disabled",
            pulsing=True,
        )
        assert btn.cget("pulsing") is True
        assert btn.is_pulsing is False  # disabled -> not actively pulsing
        btn.set_pulsing(True, state="normal", bootstyle="success-outline")
        assert btn.is_pulsing is True
        btn.set_pulsing(False, bootstyle="primary-outline")
        assert btn.is_pulsing is False
        assert btn.cget("pulsing") is False
        btn.destroy()
    finally:
        root.destroy()


