"""Theme palettes and semantic color definitions for ModernTtk.

Combines Windows 11 Fluent Design (sv_ttk) surface/elevation tokens with
Bootstrap (ttkbootstrap) semantic color roles. Canonical palette data and
color-math constants are generated from ``spec/themes.json`` into
``_themes_gen.py`` by ``tools/sync.py``.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Dict

from ._themes_gen import (
    DARK_ACTIVE_DELTA,
    DARK_HOVER_DELTA,
    DARK_ROLE_TEXT,
    DARK_SUBTLE_BLEND,
    LIGHT_ACTIVE_DELTA,
    LIGHT_HOVER_DELTA,
    LIGHT_ROLE_TEXT,
    LIGHT_SUBTLE_BLEND,
    SEMANTIC_ROLES,
    THEME_LABELS,
    THEME_SPECS,
)
from .utils import adjust_brightness, blend_colors, contrast_text_color


@dataclass
class ThemePalette:
    """Complete color palette and design token set for a ModernTtk theme."""

    name: str
    mode: str  # "light" or "dark"

    # Surface & Elevation tokens (Fluent / sv_ttk inspired)
    bg: str                 # Main window background
    surface: str            # Card / elevated surface background
    surface_alt: str        # Secondary/subtle surface (inputs, headers, striped rows)
    surface_hover: str      # Hover state on neutral surface
    surface_active: str     # Pressed state on neutral surface

    # Typography tokens
    fg: str                 # Primary text
    fg_muted: str           # Secondary / muted text
    fg_subtle: str          # Disabled / placeholder text

    # Border & Divider tokens
    border: str             # Standard control / card border
    border_strong: str      # Bottom elevation border / focused neutral border
    divider: str            # Hairline separator

    # Input control tokens
    input_bg: str
    input_fg: str
    input_border: str
    input_focus_border: str

    # Semantic color roles (ttkbootstrap inspired)
    primary: str
    secondary: str
    success: str
    info: str
    warning: str
    danger: str
    light: str
    dark: str

    # Geometry & Typography defaults
    radius_sm: int = 6
    radius_md: int = 8
    radius_lg: int = 12
    font_family: str = "Segoe UI"
    font_size: int = 10

    def role_color(self, role: str) -> str:
        """Return the base hex color for a semantic role (or hex literal)."""
        if role.startswith("#"):
            return role
        return getattr(self, role, self.primary)

    def role_hover(self, role: str) -> str:
        """Return the hover hex color for a semantic role."""
        base = self.role_color(role)
        delta = DARK_HOVER_DELTA if self.mode == "dark" else LIGHT_HOVER_DELTA
        return adjust_brightness(base, delta)

    def role_active(self, role: str) -> str:
        """Return the active/pressed hex color for a semantic role."""
        base = self.role_color(role)
        delta = DARK_ACTIVE_DELTA if self.mode == "dark" else LIGHT_ACTIVE_DELTA
        return adjust_brightness(base, delta)

    def role_subtle_bg(self, role: str) -> str:
        """Return a soft tinted background for badges, alerts, or ghost hovers."""
        base = self.role_color(role)
        factor = DARK_SUBTLE_BLEND if self.mode == "dark" else LIGHT_SUBTLE_BLEND
        return blend_colors(self.surface, base, factor)

    def role_text(self, role: str) -> str:
        """Return the contrasting foreground color for a filled role background."""
        if role == "light":
            return LIGHT_ROLE_TEXT
        if role == "dark":
            return DARK_ROLE_TEXT
        return contrast_text_color(self.role_color(role))

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "ThemePalette":
        return cls(**data)


BUILTIN_THEMES: Dict[str, ThemePalette] = {
    theme_id: ThemePalette(**spec)
    for theme_id, spec in THEME_SPECS.items()
}

__all__ = [
    "BUILTIN_THEMES",
    "SEMANTIC_ROLES",
    "THEME_LABELS",
    "ThemePalette",
]
