//! **ModernRust** — Windows 11 Fluent & semantic UI component library for `egui`,
//! inspired by `ModernTtk`.

pub mod anim;
pub mod icons;
pub mod menu;
pub mod panel;
pub mod prompt;
pub mod theme;
pub mod widgets;

pub use icons::{icon_style, set_icon_style, use_duotone_icons, Icon, IconStyle};
pub use menu::{menu_button, show_menu_body, MenuEntry};
pub use panel::{edge_collapse_tab, section_card, side_panel_header};
pub use prompt::{PromptBox, PromptOutcome, ToastItem, ToastStack};
pub use theme::{Role, ThemePalette, ThemePreset};
pub use widgets::{
    chip, fluent_switch, modern_button, progress_bar, pulsing_button, segmented_pill, ButtonVariant,
};

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn theme_contrast_and_roles_are_valid() {
        for &preset in ThemePreset::ALL {
            let p = preset.palette();
            assert!(!p.name.is_empty());
            let fg_primary = p.role_text(Role::Primary);
            assert_ne!(fg_primary, p.role_color(Role::Primary));
            let _ = p.role_hover(Role::Success);
            let _ = p.role_active(Role::Danger);
            let _ = p.role_subtle_bg(Role::Warning);
        }
    }

    #[test]
    fn animation_curves_respect_unit_bounds() {
        assert_eq!(anim::ease_out_cubic(0.0), 0.0);
        assert_eq!(anim::ease_out_cubic(1.0), 1.0);
        assert!(anim::ease_out_cubic(0.5) > 0.5);
        assert_eq!(anim::ease_in_out_cubic(0.0), 0.0);
        assert_eq!(anim::ease_in_out_cubic(1.0), 1.0);
    }

    #[test]
    fn toast_stack_caps_and_prunes_expired() {
        let mut stack = ToastStack::default();
        for i in 0..7 {
            stack.push_with_duration(format!("T{i}"), "msg", Role::Info, i as f64, 3.0);
        }
        assert_eq!(stack.len(), 5);
        stack.prune(20.0);
        assert!(stack.is_empty());
    }

    #[test]
    fn all_discovered_svg_icons_rasterize_cleanly() {
        assert!(Icon::ALL.len() >= 700, "expected at least 700 icons, got {}", Icon::ALL.len());
        assert!(Icon::CATEGORIES.len() >= 14, "expected at least 14 categories");
        assert_eq!(Icon::from_name("git_branch"), Some(Icon::GitBranch));
        assert_eq!(Icon::from_name("GitBranch"), Some(Icon::GitBranch));
        assert_eq!(Icon::GitBranch.snake_name(), "git_branch");
        let p = ThemePreset::FluentLight.palette();
        for &ic in Icon::ALL {
            let img = icons::rasterize_svg(ic.svg_source(), 32, p.fg, p.primary)
                .unwrap_or_else(|| panic!("SVG icon {:?} failed to rasterize", ic));
            assert_eq!(img.size, [32, 32]);
            assert!(
                img.pixels.iter().any(|px| px.a() > 0),
                "SVG icon {:?} rendered completely blank",
                ic
            );
        }
    }

    #[test]
    fn icon_px_bucketing_reduces_cache_churn() {
        assert_eq!(icons::quantize_px(13), 14);
        assert_eq!(icons::quantize_px(14), 14);
        assert_eq!(icons::quantize_px(33), 36);
        assert_eq!(icons::quantize_px(35), 36);
        assert_eq!(icons::quantize_px(65), 72);
        assert_eq!(icons::quantize_px(500), 256);
    }

    #[test]
    fn apply_to_egui_is_idempotent_and_switches_themes() {
        let ctx = egui::Context::default();
        let dark = ThemePreset::FluentDark.palette();
        let light = ThemePreset::FluentLight.palette();
        dark.apply_to_egui(&ctx);
        assert!(ctx.global_style().visuals.dark_mode);
        // Second call hits the palette cache without error
        dark.apply_to_egui(&ctx);
        assert!(ctx.global_style().visuals.dark_mode);
        // Switching theme invalidates cache and updates visuals
        light.apply_to_egui(&ctx);
        assert!(!ctx.global_style().visuals.dark_mode);
    }

    #[test]
    fn theme_spec_parity_and_aliases() {
        assert_eq!(ThemePreset::ALL.len(), 11);
        assert_eq!(ThemePreset::from_name("rccp_blue"), Some(ThemePreset::RccpBlue));
        assert_eq!(ThemePreset::from_name("rccp_teal"), Some(ThemePreset::RccpTeal));
        assert_eq!(ThemePreset::from_name("rccp_fuchsia"), Some(ThemePreset::RccpFuchsia));
        assert_eq!(ThemePreset::from_name("obsidian_paper"), Some(ThemePreset::ObsidianPaper));
        assert_eq!(ThemePreset::from_name("obsidian"), Some(ThemePreset::ObsidianPaper));
        assert_eq!(ThemePreset::from_name("dracula"), Some(ThemePreset::Dracula));
        assert_eq!(ThemePreset::Dracula.palette().bg, theme::rgb(40, 42, 54));
        assert_eq!(ThemePreset::ObsidianPaper.palette().bg, theme::rgb(22, 24, 29));
    }

    #[test]
    fn menu_entry_accepts_borrowed_and_owned_strings() {
        let a = MenuEntry::command("save", "Save").with_shortcut("Ctrl+S");
        let b = MenuEntry::command("open", String::from("Open")).with_shortcut(String::from("Ctrl+O"));
        let c = MenuEntry::section("Document");
        assert!(matches!(a, MenuEntry::Command { .. }));
        assert!(matches!(b, MenuEntry::Command { .. }));
        assert!(matches!(c, MenuEntry::Section(_)));
    }

    #[test]
    fn icon_style_toggle_and_parsing() {
        assert_eq!(IconStyle::ALL, &[IconStyle::Duotone, IconStyle::Mono]);
        assert_eq!(IconStyle::from_name("duotone"), Some(IconStyle::Duotone));
        assert_eq!(IconStyle::from_name("fluent"), Some(IconStyle::Duotone));
        assert_eq!(IconStyle::from_name("mono"), Some(IconStyle::Mono));
        assert_eq!(IconStyle::from_name("monochrome"), Some(IconStyle::Mono));
        assert_eq!(IconStyle::from_name("unknown"), None);
        assert_eq!(IconStyle::Duotone.id(), "duotone");
        assert_eq!(IconStyle::Mono.id(), "mono");

        set_icon_style(IconStyle::Mono);
        assert_eq!(icon_style(), IconStyle::Mono);
        use_duotone_icons(true);
        assert_eq!(icon_style(), IconStyle::Duotone);
        use_duotone_icons(false);
        assert_eq!(icon_style(), IconStyle::Mono);
        set_icon_style(IconStyle::Duotone);
        assert_eq!(icon_style(), IconStyle::Duotone);
    }

    #[test]
    fn pulsing_button_renders_in_pulsing_calm_and_disabled_states() {
        let ctx = egui::Context::default();
        let p = ThemePreset::FluentLight.palette();
        let mut out = ctx.run_ui(egui::RawInput::default(), |ui| {
            egui::CentralPanel::default().show(ui, |ui| {
                let r1 = pulsing_button(
                    ui,
                    &p,
                    "Validate & Commit to DB",
                    Role::Success,
                    ButtonVariant::Outline,
                    Some(Icon::CircleCheck),
                    true,
                );
                assert!(r1.rect.width() > 140.0);
                let r2 = pulsing_button(
                    ui,
                    &p,
                    "Validate & Commit to DB",
                    Role::Primary,
                    ButtonVariant::Outline,
                    Some(Icon::CircleCheck),
                    false,
                );
                assert_eq!(r1.rect.size(), r2.rect.size());
                let r3 = ui
                    .add_enabled_ui(false, |ui| {
                        pulsing_button(
                            ui,
                            &p,
                            "Validate & Commit to DB",
                            Role::Primary,
                            ButtonVariant::Outline,
                            Some(Icon::CircleCheck),
                            true,
                        )
                    })
                    .inner;
                assert!(!r3.enabled());
            });
        });
        out.textures_delta.clear();
    }
}
