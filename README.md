# Herdr Pane Focus

An optional layout and two standalone themes for Herdr Desktop 0.1.21. The layout keeps the stock sidebar, tabs, and pane headers while thickening the equal resting and focused pane border to 2 px (zero resize on focus switch) and increasing the inactive-pane dimming veil to `0.35`. Ink uses graphite and lavender. Paper uses warm off-white and plum.

![Ink theme with an 8 px gap, a highlighted Build pane, and two dimmed panes](screenshots/gap-8.png)

[See screenshots of the Desktop styling options](#screenshot-gallery) and [compare the terminal UI settings in PR #15](#compatibility-with-herdr-pr-15).

## Install in Herdr Desktop

1. Copy [herdr-pane-focus.json](layouts/herdr-pane-focus.json) into `~/.config/herdr-app/layouts/`.
2. Copy [herdr-pane-ink.json](themes/herdr-pane-ink.json) and [herdr-pane-paper.json](themes/herdr-pane-paper.json) into `~/.config/herdr-app/themes/`. For a custom App home, use its corresponding folders. Choose unused filenames if any destination is already taken.
3. Switch to `herdr-pane-focus`. Pick Ink and Paper with the Desktop theme picker, or run the following from a shell with the Desktop CLI on its path.

```sh
herdr-app do layout.switch '{"name":"herdr-pane-focus"}'
herdr-app do app.theme '{"name":"herdr-pane-ink"}'
herdr-app do app.theme '{"name":"herdr-pane-paper"}'
```

The picker saves each theme to its matching light or dark slot on the active layout. The layout can also inherit your current theme. The themes work independently on other layouts.

To remove the pack, switch back to your prior layout. If another layout references either theme, choose an available replacement there before moving the three pack files out of the App home.

## Adjusting styling options

You can customize layout spacing, themes, pane focus borders, and typography directly in Herdr Desktop or by editing the installed JSON files inside `~/.config/herdr-app/` (or your `$HERDR_APP_HOME`).

### 1. Built-in layout options & UI controls (instant reload)

Open **Settings → Look → Layout** while `herdr-pane-focus` is active to toggle the built-in layout options, or set them under `"layouts"` in `~/.config/herdr-app/settings.json`:

| Option | Values | Default | Effect |
| --- | --- | --- | --- |
| `pane_gaps` | `off`, `4`, `8`, `12` | `off` | Adds gap spacing (px), `11px` rounded corners, and visible borders between split panes |
| `sidebar_button` | `rail`, `hide` | `rail` | Makes the sidebar button collapse the sidebar to a slim rail or hide the sidebar entirely |
| `space_marks` | `color`, `letter` | `color` | Chooses color dots or letters for spaces in the sidebar |
| `helpers` | `show`, `folded` | `show` | Shows or folds helper sub-agent rows |

Example `~/.config/herdr-app/settings.json` snippet:

```json
{
  "appearance": "dark",
  "zoom": 1.0,
  "layouts": {
    "herdr-pane-focus": {
      "pane_gaps": "8",
      "sidebar_button": "rail",
      "space_marks": "color",
      "helpers": "show"
    }
  }
}
```

You can also adjust global zoom, appearance (`"system"`, `"dark"`, or `"light"`), font family/size, `terminal_line_height`, `terminal_padding`, or `minimum_contrast` in **Settings** or `settings.json`, or run `herdr-app do app.zoom_in`, `app.zoom_out`, or `app.zoom_reset`. This layout supplies its own `terminal_padding` at the root of the layout JSON. Edit that value to change the padding while this layout is active.

### 2. Customizing theme colors (`themes/herdr-pane-ink.json` & `themes/herdr-pane-paper.json`)

Edit the installed theme JSON files to tune terminal or UI colors:

- **Terminal palette (top-level):** `background`, `foreground`, `selection`, `cursor`, and `ansi` (16 ANSI colors).
- **Focus & chrome roles (`colors`):**
  - `accent` / `accent_foreground` — focused pane outline and active highlight (`#C6B6FF` in Ink, `#523C8B` in Paper).
  - `border` — unfocused pane borders and dividers (`#596780` in Ink, `#798399` in Paper).
  - `foreground`, `muted`, `dim` — chrome text hierarchy.
  - `working`, `blocked`, `done`, `idle`, `unknown` — agent status colors.

### 3. Customizing pane focus border & dimming veil (`layouts/herdr-pane-focus.json`)

In `layouts/herdr-pane-focus.json`, find the `"id": "main"` block (`content.pane`) to adjust pane geometry:

- `focus`: `{ "width": 2, "color": "accent" }` — focused pane border thickness (logical px) and color role. Keep `border.width` equal to `focus.width` so switching focus does not resize terminal grids.
- `border`: `{ "width": 2, "color": "background" }` — unfocused pane border when `pane_gaps` is `off` (switched to `"border"` when `pane_gaps` is `4`, `8`, or `12`).
- `focus_lone`: `false` by default; set `true` to highlight the pane border even when only a single unsplit pane is open.
- `veil`: `0.35` — dimming overlay (`0.0`–`1.0`) on unfocused panes; increase for stronger focus contrast or set `0` to disable dimming.
- `header`: `{ "height": 32, "program_background": true }` — pane header bar height and background tinting.

## Screenshot gallery

Captured in Herdr Desktop 0.1.21 on macOS with Core 0.1.23. The fixture uses synthetic spaces, pane names, terminal output, and helper status.

| What to change | Screenshots |
| --- | --- |
| **Settings → Look → Layout** | [All four layout controls](screenshots/layout-settings.png) |
| Pane gaps | [Off](screenshots/gap-off.png) · [4 px](screenshots/gap-4.png) · [8 px](screenshots/gap-8.png) · [12 px](screenshots/gap-12.png) |
| Sidebar button | [Fold to rail](screenshots/sidebar-rail.png) · [Hide sidebar](screenshots/sidebar-hide.png) |
| Space marks | [Color dots](screenshots/gap-8.png) · [Letters](screenshots/space-letters.png) |
| Helpers | [Shown under Build](screenshots/gap-8.png) · [Folded into a count](screenshots/helpers-folded.png) |
| Themes | [Ink dark palette](screenshots/gap-8.png) · [Paper light palette](screenshots/paper.png) |
| Typography | [Default](screenshots/gap-8.png) · [Larger text, looser line height, and 1.2× zoom](screenshots/typography.png) |
| Pane borders, veil, padding, and header | [Pack defaults](screenshots/gap-off.png) · [4 px borders, veil off, extra padding, and a 50 px header](screenshots/custom-pane.png) |
| Single visible pane focus | [`focus_lone: true` on a zoomed pane](screenshots/focus-lone.png) |

## Compatibility with Herdr PR #15

Herdr Desktop 0.1.21 uses its own layout, theme, and settings JSON. [Herdr PR #15](https://github.com/tayiorbeii/herdr/pull/15) is a combined test build for the terminal UI. Its TOML settings cannot be copied into Desktop. Several effects have Desktop counterparts with different scope or units.

| Terminal UI setting in PR #15 | Desktop 0.1.21 counterpart |
| --- | --- |
| `rounded_borders` | Layout pane `corners.radii`. The pack uses rounded pane corners when gaps are enabled. The TUI switch also rounds other kinds of frames. |
| `pane_border_style`, `pane_border_style_active`, `pane_border_style_inactive` | Desktop draws solid pane outlines with configurable width and color. The TUI's light, heavy, double, and dashed glyph styles are specific to terminal frames. |
| `pane_border_active`, `pane_border_inactive` | Pane `focus.color` and `border.color` select Desktop theme roles. These color the outline. The header uses its own styling. |
| `pane_gap_cells` | Pane `gap` and the pack's `pane_gaps` choices use logical pixels. |
| `pane_padding_cells` | `terminal_padding` sets horizontal and vertical terminal insets in logical pixels. |
| `sidebar_padding_cells` | Layout nodes can have padding. The stock Desktop sidebar has no equivalent setting for cell-based insets inside each expanded section. |
| `pane_title_tokens`, `pane_manual_label_first` | Desktop has pane header components and `pane.rename`. The stock header has no TOML-style token composer or label precedence switch. |
| `pane_border_identity_token` | Desktop's pane color roles are defined in the layout. The stock layout has no metadata-driven border color option. |
| `pane_inactive_bg` | Desktop's pane and theme backgrounds are configurable. There is no built-in inactive-only tint limited to terminal-default background cells. |
| `inactive_pane_dim_percent`, `inactive_pane_dim_exclude_processes` | Desktop's `veil` overlays the inactive pane. The TUI dimmer targets eligible text colors. Desktop has no matching process-exclusion control, and the TUI exclusion setting is currently inert. |
| `active_tab_fg`, `active_tab_bg` | The stock tab uses theme or program colors. Desktop has no independent active-tab foreground/background settings in this layout. |
| `popup_bg`, `popup_border` | Desktop overlays use their components and theme roles. There are no matching settings for the TUI's terminal popups. |

## License

The layout is adapted from [Herdr Desktop's Main layout at v0.1.21](https://github.com/herdrdev/herdr-app/blob/4e6c8b3b3a146925aeae9069d4c06d328c2c44a1/defaults/layouts/main.json) with equal 2 px resting/focused pane borders (`border.width` and `focus.width`) and stronger inactive-pane dimming (`veil: 0.35`). It relies on Herdr Desktop's bundled UI components. This pack is licensed under [Apache 2.0](LICENSE).
