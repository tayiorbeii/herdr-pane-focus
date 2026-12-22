# Herdr Pane Focus

An optional layout, two standalone themes, and four small mods for Herdr Desktop 0.1.21. Out of the box the layout looks like the stock sidebar, tabs, and pane headers, with equal 2 px resting and focused pane borders (so switching focus never resizes a terminal) and a stronger `0.35` inactive-pane veil. Ink uses graphite and lavender. Paper uses warm off-white and plum.

Everything else is opt-in: pane header titles, focus cues and accents, header rules, active tab colors, sidebar spacing, styled menus, and a floating terminal popup. Each one has a Settings choice, and the exact values can be set in JSON.

![Ink theme with an 8 px gap, a highlighted Build pane, and two dimmed panes](screenshots/gap-8.png)

[View all screenshots inline](SCREENSHOTS.md).

## Install in Herdr Desktop

1. Copy [herdr-pane-focus.json](layouts/herdr-pane-focus.json) into `~/.config/herdr-app/layouts/`.
2. Copy the four folders in [mods/](mods) (`pane-focus-header`, `pane-focus-tabs`, `pane-focus-side`, and `pane-focus-popup`) into `~/.config/herdr-app/mods/`. Keep the folder names. The layout loads them by name.
3. Copy [herdr-pane-ink.json](themes/herdr-pane-ink.json) and [herdr-pane-paper.json](themes/herdr-pane-paper.json) into `~/.config/herdr-app/themes/`. Choose unused theme filenames if either is already taken.
4. Switch to `herdr-pane-focus`. Pick Ink and Paper with the Desktop theme picker, or run the following from a shell with the Desktop CLI on its path.

```sh
herdr-app do layout.switch '{"name":"herdr-pane-focus"}'
herdr-app do app.theme '{"name":"herdr-pane-ink"}'
herdr-app do app.theme '{"name":"herdr-pane-paper"}'
```

For a custom App home (`$HERDR_APP_HOME`), use its `layouts/`, `mods/`, and `themes/` folders instead. The picker saves each theme to its matching light or dark slot on the active layout. The themes also work on other layouts.

**Updating from an earlier version:** copy the `mods/` folders as well as the layout. The layout now draws the sidebar, tabs, and pane headers through the pack mods. With every option at its default, they render the same as before. The pack mods keep their own saved state, so folded helpers and machine groups, and each space's Files or Changes pick, start fresh once after the update.

**Removing the pack:** switch back to your previous layout, then remove `layouts/herdr-pane-focus.json` and the four `mods/pane-focus-*` folders. If another layout uses either theme, pick a replacement there before removing the theme files.

## Adjusting styling options

Open **Settings → Look → Layout** while `herdr-pane-focus` is active, or set the same keys under `"layouts"` in `~/.config/herdr-app/settings.json`. All values are strings except the four on/off switches. Choose **Layout** (or **Stock**) to keep the value from the layout JSON or the stock look.

### Panes

| Option | Values | Default | Effect |
| --- | --- | --- | --- |
| `pane_gaps` | `off`, `2`, `4`, `6`, `8`, `12` | `off` | Gap between split panes in px, with `11px` rounded corners and visible borders. |
| `inactive_fade` | `layout`, `0`, `15`, `35`, `55`, `75` | `layout` | Inactive pane fade in percent. The pack starts at 35%. |
| `pane_outline` | `layout`, `thin`, `thick`, `high_contrast`, `focus_only`, `off` | `layout` | Outline preset. Thin and Thick draw equal 1 or 4 px outlines. High contrast uses the theme's foreground for focus. Focus only keeps the resting outline transparent. |
| `pane_frame_background` | `layout`, `chrome`, `raised` | `layout` | Background of the pane frame. The theme sets the terminal background separately. |
| `square_panes` | `false`, `true` | `false` | Removes pane rounding. |
| `highlight_single_pane` | `false`, `true` | `false` | Shows the focus outline on a single or zoomed pane. |
| `pane_terminal_padding` | `layout`, `none`, `tight`, `compact`, `roomy`, `wide` | `layout` | Space around terminal text, `[horizontal, vertical]` in px: none `[0, 0]`, tight `[2, 4]`, compact `[4, 6]`, roomy `[16, 24]`, wide `[24, 36]`. Layout uses the root `terminal_padding` (`[6, 18]`). |

### Pane headers

| Option | Values | Default | Effect |
| --- | --- | --- | --- |
| `pane_header_height` | `layout`, `compact`, `tall` | `layout` | Layout (32 px), compact (24 px), or tall (44 px). |
| `pane_header_mode` | `layout`, `bottom`, `hover`, `bottom_hover` | `layout` | Puts headers at the bottom of each pane, shows them only on hover, or both. |
| `plain_pane_header` | `false`, `true` | `false` | Keeps the theme background in headers instead of the program's background. |
| `header_title` | `stock`, `name_folder`, `name_branch`, `agent_first`, `title_first`, `name_only` | `stock` | What the title shows: the stock name with folder and branch, the name with only the folder or only the branch, the agent name first, the program's own title first, or the name alone. |
| `manual_label_first` | `true`, `false` | `true` | A name you gave the pane (**Rename** or `pane.rename`) always comes first. |
| `header_focus_cue` | `none`, `bar`, `dot`, `underline`, `tint`, `frame` | `none` | Marks the focused pane's header with a side bar, a dot, an underline on the terminal edge, a tint, or an inset frame. The cue's space is reserved in every header, so text never moves when focus changes. |
| `header_accents` | `off`, `labels`, `status`, `both` | `off` | Colors each header's cue from a terminal label, from agent status (working, blocked, done), or both. When no focus cue is chosen, accents draw as a side bar. On the focused pane, the focus cue's color wins. |
| `header_rule` | `none`, `solid`, `double`, `dashed`, `rounded` | `none` | A rule on the header's terminal edge, or a rounded outline around the header. The focused pane's rule uses the focus cue color when a cue is on. |
| `header_resting_text` | `stock`, `soft`, `faint`, `quiet` | `stock` | Unfocused header text at 75% or 50% opacity, or with the folder and branch hidden. |
| `header_type` | `stock`, `small`, `large`, `bold`, `light` | `stock` | Header text at 11.5 or 14 px, or with a heavier or lighter weight. |

### Tabs, sidebar, menus, and popup

| Option | Values | Default | Effect |
| --- | --- | --- | --- |
| `active_tab` | `sheet`, `accent`, `raised`, `contrast`, `outline`, `theme` | `sheet` | Active tab colors: the stock sheet look, the theme accent, the raised surface, high contrast, an accent line on top, or your own `active_tab_background` and `active_tab_foreground` roles. |
| `sidebar_button` | `rail`, `hide` | `rail` | The sidebar button folds the sidebar to a rail or hides it. |
| `space_marks` | `color`, `letter` | `color` | Color dots or letters for spaces. |
| `helpers` | `show`, `folded` | `show` | Shows or folds helper sub-agent rows. |
| `spaces_padding`, `agents_padding` | `stock`, `none`, `compact`, `roomy`, `wide` | `stock` | Padding around the Spaces and Agents lists, `[vertical, horizontal]` in px: stock `[0, 8]`, none `[0, 0]`, compact `[4, 4]`, roomy `[8, 12]`, wide `[12, 16]`. Vertical padding scrolls with the list. Horizontal padding insets the rows, so the margin beside them is not clickable. The rail and sidebar width stay the same. |
| `popup_corners` | `herdr`, `square`, `soft`, `round` | `herdr` | Corner radius of the pack's menus (tab overflow, space, and machine menus) and the terminal popup: Herdr's own frame, or a pack-drawn card with 0, 12, or 18 px corners. |
| `popup_border` | `solid`, `double`, `dashed`, `accent`, `none` | `solid` | Border of those pack-drawn cards. On the terminal popup, `dashed` draws a solid frame with a dashed rule under the title. |
| `popup_size` | `small`, `medium`, `large`, `wide`, `tall` | `medium` | Terminal popup size: 560×320 px, 760×440 px, or 80%×75%, 90%×45%, 50%×85% of the window. |
| `popup_mode` | `dialog`, `window` | `dialog` | A centered dialog that dims the window, or a floating window you can drag that leaves the panes undimmed. |

Example `~/.config/herdr-app/settings.json` snippet:

```json
{
  "layouts": {
    "herdr-pane-focus": {
      "pane_gaps": "8",
      "inactive_fade": "55",
      "pane_outline": "thick",
      "header_title": "name_branch",
      "header_focus_cue": "underline",
      "header_rule": "solid",
      "header_resting_text": "soft",
      "active_tab": "accent",
      "spaces_padding": "roomy",
      "popup_corners": "round",
      "popup_border": "accent",
      "popup_size": "large"
    }
  }
}
```

You can also adjust zoom, appearance (`"system"`, `"dark"`, or `"light"`), font family and size, `terminal_line_height`, `terminal_padding`, and `minimum_contrast` in **Settings** or `settings.json`.

### Terminal popup

Run **Terminal popup** from the command palette, or `herdr-app do mod.open '{"name":"pane-focus-popup"}'`, to open your shell in a floating card. It starts in the focused pane's folder, or in your home folder for remote spaces. Running the command again closes it. So does the close button, typing `exit`, or clicking outside the dialog. <kbd>Esc</kbd> goes to the shell, as it does in panes.

Closing the popup ends its shell. Popup shells are labeled `pane_focus_popup=1` and never appear as tabs or panes. If one is left behind, for example because the app quit while the popup was open, the next open cleans it up.

### Theme colors

Edit the installed theme files to tune the terminal or UI colors:

- **Terminal palette (top level):** `background`, `foreground`, `selection`, `cursor`, and `ansi` (16 ANSI colors).
- **Chrome roles (`colors`):**
  - `accent` / `accent_foreground`: focused pane outline and highlights (`#C6B6FF` in Ink, `#523C8B` in Paper).
  - `border`: unfocused pane borders and dividers (`#596780` in Ink, `#798399` in Paper).
  - `foreground`, `muted`, `dim`: chrome text hierarchy.
  - `working`, `blocked`, `done`, `idle`, `unknown`: agent status colors.

The pack mods also read these optional roles. Add any of them to a theme's `colors`, or to a `colors` object at the root of the layout to apply them under every theme. Each falls back to the color in parentheses. Values are `#rrggbb` or `#rrggbbaa` hex.

| Role | Used for |
| --- | --- |
| `pane_title_focused` (`foreground`), `pane_title_resting` (`muted`) | Header title text, unless the header shows the program's own background. |
| `pane_focus_cue` (`accent`) | The focus cue and the focused pane's rule. |
| `pane_header_rule` (`border`) | Header rules on unfocused panes. |
| `active_tab_background`, `active_tab_foreground` (the sheet colors) | `active_tab: "theme"`. |
| `popup_background` (`popover`), `popup_border` (`border`), `popup_title` (`foreground`) | The terminal popup and pack-drawn menu cards. |

```json
{
  "colors": {
    "pane_focus_cue": "#F2C46D",
    "pane_title_resting": "#8A93A6",
    "active_tab_background": "#2E2A44",
    "active_tab_foreground": "#E8E2FF",
    "popup_border": "#7AA2F7"
  }
}
```

### Exact pane colors and geometry

For exact values, edit the installed `layouts/herdr-pane-focus.json`. Find the `"id": "main"` block and edit `content.pane`. Color fields accept theme roles such as `accent` and hex colors such as `#C6B6FF`.

- `focus`: `{ "width": 2, "color": "accent" }` sets the focused pane border thickness (logical px) and color. Keep `border.width` equal to `focus.width`. A border takes space from the terminal, so unequal widths resize the grid when focus moves.
- `border`: `{ "width": 2, "color": "background" }` sets the unfocused pane border. With gaps enabled, also edit `options.pane_gaps.set.<gap>.main.content.pane.border` if you want the same values in that gap preset.
- `background`: the frame fill. For the terminal's default cell background, edit the theme's top-level `background`.
- `focus_lone`: `false` by default. Set it to `true` to highlight a single unsplit pane.
- `veil`: `0.35`, the dimming overlay (`0.0`–`1.0`) on unfocused panes. Set it to `0` to turn dimming off.
- `header`: `{ "height": 32, "program_background": true }` sets the header height and whether it takes the program's background.

### Exact header and sidebar settings

The header mod also reads `props` on `content.pane.header.content` in the `main` block:

```json
"header": {
  "content": {
    "mod": "pane-focus-header",
    "props": {
      "title": ["name", "agent", "branch", "label:ticket"],
      "accent_label": "accent",
      "accent_colors": { "frontend": "#7AA2F7", "infra": "working" },
      "font_size": 13
    }
  },
  "program_background": true,
  "height": 32
}
```

- `title` replaces the `header_title` preset with a list of tokens. The first non-empty value is the title. The rest follow it, joined with `·`. Tokens: `name`, `program`, `agent`, `title`, `space`, `tab`, `folder`, `branch`, and `label:<key>` for a terminal label. With `manual_label_first`, a name you gave the pane still comes first.
- `accent_label` is the terminal label that `header_accents: "labels"` reads (default `accent`). Its value can be a theme role (`working`), a hex color (`#7AA2F7`), or any other word, which gets a stable color from the theme's ANSI palette. `accent_colors` maps those words to colors (hex or a theme role). Set a label with `hc label t7 accent=frontend`, or start a program with `hc run --label accent=frontend`.
- `font_size` sets the header text size in px and overrides `header_type`'s size.

For exact sidebar list padding, add `"padding": [vertical, horizontal]` to the `props` of the `spaces` or `agents` block. It overrides `spaces_padding` or `agents_padding` for that list. The folded rail always uses no horizontal padding.

## What Desktop 0.1.21 leaves to Herdr

Some styling stays with Herdr itself, so the pack can't change it:

- **Pane outlines are solid.** Herdr draws one solid outline per pane in the width and color you set. Double, dashed, and rounded styles apply only to what the pack draws: header rules, menu cards, and the terminal popup.
- **Dimming covers the whole pane.** Inactive panes fade through the veil overlay. The pack can't tint or dim individual terminal cells or text colors. `header_resting_text` fades only the header.
- **Herdr's own overlays keep their frame.** Settings, the command palette, the terminal right-click menu, and notifications keep Herdr's frame with 8 px corners. The pack restyles only the menus and popup it opens.
- **The popup terminal uses the theme background.** The popup's card, border, padding, and title bar follow the popup options and roles. The terminal cells inside use the theme's `background`, like every pane.
- **A dialog popup survives layout switches.** Like Herdr's own dialogs, an open `dialog` popup stays open when you switch layouts. A `window` popup belongs to its layout, so switching layouts closes it and ends its shell.

## Screenshot gallery

[View the full inline gallery](SCREENSHOTS.md).

Captured in Herdr Desktop 0.1.21 on macOS with Core 0.1.23. The fixture uses synthetic spaces, pane names, terminal output, and helper status.

| What to change | Screenshots |
| --- | --- |
| **Settings → Look → Layout** | [Layout controls](screenshots/layout-settings.png) |
| Pane gaps | [Off](screenshots/gap-off.png) · [4 px](screenshots/gap-4.png) · [8 px](screenshots/gap-8.png) · [12 px](screenshots/gap-12.png) |
| Sidebar button | [Fold to rail](screenshots/sidebar-rail.png) · [Hide sidebar](screenshots/sidebar-hide.png) |
| Space marks | [Color dots](screenshots/gap-8.png) · [Letters](screenshots/space-letters.png) |
| Helpers | [Shown under Build](screenshots/gap-8.png) · [Folded into a count](screenshots/helpers-folded.png) |
| Themes | [Ink dark palette](screenshots/gap-8.png) · [Paper light palette](screenshots/paper.png) |
| Typography | [Default](screenshots/gap-8.png) · [Larger text, looser line height, and 1.2× zoom](screenshots/typography.png) |
| Appearance presets | [Thick outlines, 55% fade, square corners, and roomier padding](screenshots/visual-presets.png) |
| Pane borders, veil, padding, and header | [Pack defaults](screenshots/gap-off.png) · [4 px borders, veil off, extra padding, and a 50 px header](screenshots/custom-pane.png) |
| Single visible pane focus | [`focus_lone: true` on a zoomed pane](screenshots/focus-lone.png) |
| Pane header titles and focus cues | [Name and branch, underline cue, solid rule, soft resting text](screenshots/header-focus-cue.png) · [Label accents with a bar cue and double rule](screenshots/header-accents.png) · [Bottom headers, tall, large type, dot cue, rounded rule](screenshots/header-bottom.png) |
| Active tab and sidebar spacing | [Accent tab with roomy sidebar padding](screenshots/active-tab-sidebar-padding.png) · [Paper with a contrast tab, tint cue, and dashed rule](screenshots/paper-header-tabs.png) |
| Pack menus | [Round corners with a double border](screenshots/pack-menu-round.png) |
| Terminal popup | [Dialog](screenshots/terminal-popup.png) · [Wide window with round corners and an accent border](screenshots/terminal-popup-window.png) · [Small dialog on Paper](screenshots/paper-terminal-popup.png) |

## License

The layout is adapted from [Herdr Desktop's Main layout at v0.1.21](https://github.com/herdrdev/herdr-app/blob/4e6c8b3b3a146925aeae9069d4c06d328c2c44a1/defaults/layouts/main.json). The `pane-focus-header`, `pane-focus-tabs`, and `pane-focus-side` mods are derived from Herdr Desktop's `sheet-pane`, `sheet-tabs`, and `sheet-side` mods at the same release. Each derived file carries a modification notice. Herdr Desktop is licensed under Apache 2.0. The bundled icons are Lucide icons (ISC) as shipped with Herdr Desktop. See [NOTICE](NOTICE) and [licenses/LICENSE-Lucide.txt](licenses/LICENSE-Lucide.txt).

This pack is licensed under [Apache 2.0](LICENSE).
