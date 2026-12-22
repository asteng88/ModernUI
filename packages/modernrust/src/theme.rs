//! Theme palettes and semantic color roles for ModernRust.
//!
//! Combines Windows 11 Fluent Design surface/elevation tokens with Bootstrap semantic
//! color roles (`Primary`, `Secondary`, `Success`, `Info`, `Warning`, `Danger`, `Light`, `Dark`).
//! Canonical palette data and color-math constants are generated from `spec/themes.json`
//! into `src/themes_gen.rs` by `tools/sync.py`.

use egui::{Color32, CornerRadius, Stroke, Visuals};

include!("themes_gen.rs");

/// Semantic color role for buttons, badges, toasts, alerts, and indicators.
#[derive(Clone, Copy, PartialEq, Eq, Debug, Default, Hash)]
pub enum Role {
    #[default]
    Primary,
    Secondary,
    Success,
    Info,
    Warning,
    Danger,
    Light,
    Dark,
}

/// Complete Fluent + semantic color token set for a ModernRust theme.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct ThemePalette {
    pub name: &'static str,
    pub dark: bool,

    // Surface & Elevation
    pub bg: Color32,
    pub surface: Color32,
    pub surface_alt: Color32,
    pub surface_hover: Color32,
    pub surface_active: Color32,

    // Typography
    pub fg: Color32,
    pub fg_muted: Color32,
    pub fg_subtle: Color32,

    // Borders & Dividers
    pub border: Color32,
    pub border_strong: Color32,
    pub divider: Color32,

    // Inputs
    pub input_bg: Color32,
    pub input_border: Color32,

    // Semantic roles
    pub primary: Color32,
    pub secondary: Color32,
    pub success: Color32,
    pub info: Color32,
    pub warning: Color32,
    pub danger: Color32,
    pub light: Color32,
    pub dark_role: Color32,

    // Geometry
    pub radius_sm: u8,
    pub radius_md: u8,
    pub radius_lg: u8,
}

pub const fn rgb(r: u8, g: u8, b: u8) -> Color32 {
    Color32::from_rgb(r, g, b)
}

/// Linearly blends `a` toward `b` by `t` in `[0.0, 1.0]`.
pub fn blend(a: Color32, b: Color32, t: f32) -> Color32 {
    let t = t.clamp(0.0, 1.0);
    let inv = 1.0 - t;
    Color32::from_rgba_unmultiplied(
        (a.r() as f32 * inv + b.r() as f32 * t).round() as u8,
        (a.g() as f32 * inv + b.g() as f32 * t).round() as u8,
        (a.b() as f32 * inv + b.b() as f32 * t).round() as u8,
        (a.a() as f32 * inv + b.a() as f32 * t).round() as u8,
    )
}

/// Adjusts brightness by `delta` (`> 0` lightens toward white, `< 0` darkens toward black).
pub fn adjust_brightness(c: Color32, delta: f32) -> Color32 {
    if delta >= 0.0 {
        blend(c, Color32::WHITE, delta)
    } else {
        blend(c, Color32::BLACK, -delta)
    }
}

/// Returns crisp dark or white foreground text based on perceived luminance.
pub fn contrast_text(bg: Color32) -> Color32 {
    let lum = 0.299 * (bg.r() as f32) + 0.587 * (bg.g() as f32) + 0.114 * (bg.b() as f32);
    if lum > CONTRAST_LUMINANCE_THRESHOLD_255 {
        LIGHT_ROLE_TEXT
    } else {
        Color32::WHITE
    }
}

impl ThemePalette {
    pub fn from_preset(preset: ThemePreset) -> Self {
        palette_from_preset(preset)
    }

    pub fn role_color(&self, role: Role) -> Color32 {
        match role {
            Role::Primary => self.primary,
            Role::Secondary => self.secondary,
            Role::Success => self.success,
            Role::Info => self.info,
            Role::Warning => self.warning,
            Role::Danger => self.danger,
            Role::Light => self.light,
            Role::Dark => self.dark_role,
        }
    }

    pub fn role_hover(&self, role: Role) -> Color32 {
        let base = self.role_color(role);
        let delta = if self.dark { DARK_HOVER_DELTA } else { LIGHT_HOVER_DELTA };
        adjust_brightness(base, delta)
    }

    pub fn role_active(&self, role: Role) -> Color32 {
        let base = self.role_color(role);
        let delta = if self.dark { DARK_ACTIVE_DELTA } else { LIGHT_ACTIVE_DELTA };
        adjust_brightness(base, delta)
    }

    pub fn role_subtle_bg(&self, role: Role) -> Color32 {
        let factor = if self.dark { DARK_SUBTLE_BLEND } else { LIGHT_SUBTLE_BLEND };
        blend(self.surface, self.role_color(role), factor)
    }

    pub fn role_text(&self, role: Role) -> Color32 {
        match role {
            Role::Light => LIGHT_ROLE_TEXT,
            Role::Dark => DARK_ROLE_TEXT,
            _ => contrast_text(self.role_color(role)),
        }
    }

    /// Applies this ModernRust palette to an `egui::Context`'s global visuals.
    ///
    /// Cached per `egui::Context`: calling this inside every frame's `ui()` is a zero-allocation
    /// no-op unless the active `ThemePalette` actually changed.
    pub fn apply_to_egui(&self, ctx: &egui::Context) {
        let cache_id = egui::Id::unique("modernrust_applied_palette");
        if ctx.data(|d| d.get_temp::<ThemePalette>(cache_id)) == Some(*self) {
            return;
        }
        let mut v = if self.dark { Visuals::dark() } else { Visuals::light() };
        v.panel_fill = self.surface;
        v.window_fill = self.surface;
        v.faint_bg_color = self.surface_alt;
        v.extreme_bg_color = self.input_bg;
        v.window_stroke = Stroke::new(1.0, self.border);
        v.window_corner_radius = CornerRadius::same(self.radius_lg);
        v.menu_corner_radius = CornerRadius::same(self.radius_md);
        v.selection.bg_fill = self.role_subtle_bg(Role::Primary);
        v.selection.stroke = Stroke::new(1.0, self.primary);
        v.widgets.noninteractive.bg_fill = self.surface;
        v.widgets.noninteractive.fg_stroke = Stroke::new(1.0, self.fg);
        v.widgets.noninteractive.bg_stroke = Stroke::new(1.0, self.divider);
        v.widgets.inactive.bg_fill = self.surface_alt;
        v.widgets.inactive.fg_stroke = Stroke::new(1.0, self.fg);
        v.widgets.inactive.bg_stroke = Stroke::new(1.0, self.border);
        v.widgets.inactive.corner_radius = CornerRadius::same(self.radius_sm);
        v.widgets.hovered.bg_fill = self.surface_hover;
        v.widgets.hovered.fg_stroke = Stroke::new(1.0, self.fg);
        v.widgets.hovered.bg_stroke = Stroke::new(1.0, self.primary);
        v.widgets.hovered.corner_radius = CornerRadius::same(self.radius_sm);
        v.widgets.active.bg_fill = self.surface_active;
        v.widgets.active.fg_stroke = Stroke::new(1.0, self.fg);
        v.widgets.active.bg_stroke = Stroke::new(1.5, self.primary);
        v.widgets.active.corner_radius = CornerRadius::same(self.radius_sm);
        ctx.set_visuals(v);
        ctx.data_mut(|d| d.insert_temp(cache_id, *self));
    }
}
