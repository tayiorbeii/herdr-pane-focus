// Derived from Herdr Desktop v0.1.21 defaults/mods/sheet-pane/main.js (Apache-2.0).
// Modified for herdr-pane-focus: Added customizable header text, cues, accents, and rules.

import { View, div, svg, image } from "gpui-kit";
import { h_flex } from "gpui-base";
import { checking, panes, props, run, terminals, theme } from "herdr";
import { accentColor, drawCue, drawRule, role, terminalEdgeIsTop } from "./decor.js";
import { opt } from "./options.js";
import { headerTitle } from "./title.js";

const icons = {
  right: "mods/pane-focus-header/icons/split-right.svg",
  down: "mods/pane-focus-header/icons/split-down.svg",
  zoom: "mods/pane-focus-header/icons/zoom.svg",
  unzoom: "mods/pane-focus-header/icons/unzoom.svg",
  close: "mods/pane-focus-header/icons/close.svg",
  spinner: "mods/pane-focus-header/icons/spinner.svg",
};

function icon(p, size, color) {
  if (!p?.icon) return null;
  return p.tint ? svg(p.icon).size(size).flex_none().text_color(color) : image(p.icon).w(size).h(size).flex_none();
}

function programInk(theme, background) {
  const rgb = [1, 3, 5].map(i => parseInt(background.slice(i, i + 2), 16));
  const linear = channel => {
    const srgb = channel / 255;
    return srgb <= 0.04045 ? srgb / 12.92 : ((srgb + 0.055) / 1.055) ** 2.4;
  };
  const light = 0.2126 * linear(rgb[0]) + 0.7152 * linear(rgb[1]) + 0.0722 * linear(rgb[2]);
  const black = (light + 0.05) / 0.05;
  const white = 1.05 / (light + 0.05);
  const ink = black >= white ? 0 : 255;
  const mix = weight => "#" + rgb.map(channel =>
    Math.round(channel + (ink - channel) * weight).toString(16).padStart(2, "0")
  ).join("");
  const foreground = mix(1);
  return {
    ...theme, foreground, muted: foreground, dim: mix(0.78), hover: mix(0.12),
    accent: foreground, working: foreground, blocked: foreground, done: foreground,
  };
}

function paneCommand(command, args) {
  if (!checking()) run(command, args);
}

export default class Pane extends View {
  init() { this.hovered = false; }

  button(t, id, asset, command, args) {
    return div()
      .id(id)
      .p(3)
      .rounded(4)
      .text_color(t.dim)
      .hover(s => s.bg(t.hover).text_color(t.foreground))
      .on_click((_e, cx) => {
        cx.stop_propagation();
        paneCommand(command, args);
      })
      .child(svg(asset).size(14));
  }

  render() {
    const settings = props();
    const pane = settings?.pane;
    const all = panes();
    const p = all.find(p => p.pane === pane);
    if (!p) return div();

    const base = theme();
    const background = p.program_background;
    const t = background ? programInk(base, background) : base;
    const st = p.status;
    const tokens = Array.isArray(settings.title) ? settings.title : null;
    const accentMode = opt("header_accents");
    const needsLabels = accentMode === "labels" || accentMode === "both" ||
      tokens?.some(token => typeof token === "string" && token.startsWith("label:"));
    const labels = needsLabels && p.terminal != null
      ? terminals().find(terminal => terminal.address === p.terminal)?.labels
      : null;

    const cue = opt("header_focus_cue");
    const rule = opt("header_rule");
    const accent = accentColor(base, accentMode, st, labels, settings);
    const focusColor = role(base, "pane_focus_cue", base.accent);
    const useFocusColor = p.focused && cue !== "none";
    const cueColor = (useFocusColor ? focusColor : accent) || "#00000000";
    const ruleBase = role(base, "pane_header_rule", base.border);
    const ruleColor = p.focused ? (useFocusColor ? focusColor : ruleBase) : accent || ruleBase;
    const edgeIsTop = (cue === "underline" || (rule !== "none" && rule !== "rounded")) && terminalEdgeIsTop();
    const decoration = cue === "none" && accentMode !== "off" ? "bar" : cue;

    const preset = opt("header_title");
    const { primary, secondary, meta } = headerTitle(p, tokens, labels, preset);
    const resting = p.focused ? "stock" : opt("header_resting_text");
    const fade = resting === "soft" ? 0.75 : resting === "faint" ? 0.5 : null;
    const type = opt("header_type");
    const customSize = typeof settings.font_size === "number";
    const size = customSize ? settings.font_size : type === "small" ? 11.5 : type === "large" ? 14 : 12.5;
    const stockInk = p.focused ? t.foreground : t.muted;
    const titleInk = background ? stockInk : role(t, p.focused ? "pane_title_focused" : "pane_title_resting", stockInk);
    const pic = icon(p.program, 14, p.focused ? t.foreground : t.dim);
    const flexibleTitle = tokens !== null || preset !== "stock" || type !== "stock" || customSize || cue === "dot";

    return h_flex()
      .id(`pane-head-${pane}`)
      .size_full()
      .px(14)
      .gap(8)
      .items_center()
      .when(!background, el => el.bg(t.background))
      .text_size(size)
      .when(decoration !== "none" || rule !== "none", el => el.relative())
      .when(customSize, el => el.overflow_hidden())
      .on_hover((hovered, cx) => { this.hovered = hovered; cx.notify(); })
      .on_click(() => paneCommand("pane.focus", { pane }))
      .when(decoration !== "none", el => el.child(drawCue(decoration, cueColor, edgeIsTop)))
      .when(rule !== "none", el => el.child(drawRule(rule, ruleColor, edgeIsTop)))
      .when(Boolean(pic), el => el.child(div().flex_none().opacity(fade ?? (p.focused || background ? 1 : 0.6)).child(pic)))
      .child(div().flex_none().truncate().max_w(260).font_medium().text_color(titleInk)
        .when(flexibleTitle, el => el.flex_initial().min_w(0))
        .when(type === "bold", el => el.font_semibold())
        .when(type === "light", el => el.font_normal())
        .when(fade !== null, el => el.opacity(fade))
        .child(primary))
      .when(Boolean(secondary), el => el.child(div().flex_initial().min_w(0).max_w(180).truncate().text_color(t.dim)
        .when(fade !== null, text => text.opacity(fade))
        .child(secondary)))
      .when(p.zoomed, el => el.child(h_flex().id(`ph-zoomed-${pane}`).flex_none().h(20).px(7).gap(5).items_center().rounded(6)
        .bg(t.accent + "24").text_size(11).font_medium().text_color(t.accent).cursor_pointer()
        .hover(s => s.bg(t.accent + "38")).tooltip("Show all panes")
        .on_click((_e, cx) => { cx.stop_propagation(); paneCommand("pane.zoom", { pane }); })
        .child(svg(icons.unzoom).size(12))
        .child(`Zoomed · ${all.filter(o => o.tab === p.tab).length} panes`)))
      .child(div().flex_1().truncate().text_color(t.dim)
        .when(fade !== null, el => el.opacity(fade))
        .child(resting === "quiet" ? "" : meta))
      .when(st === "working", el => el.child(svg(icons.spinner).size(12).flex_none().text_color(t.working).spin(900)))
      .when(st === "blocked", el => el.child(div().flex_none().px(6).h(18).flex().items_center().rounded(5).bg(t.blocked + "26").text_size(10.5).font_semibold().text_color(t.blocked).child("Needs you")))
      .when(st === "done", el => el.child(div().size(7).flex_none().rounded(4).bg(t.done)))
      .when(this.hovered, el => el
        .child(this.button(t, `ph-r-${pane}`, icons.right, "pane.split", { direction: "right", pane }))
        .child(this.button(t, `ph-d-${pane}`, icons.down, "pane.split", { direction: "down", pane }))
        .child(this.button(t, `ph-z-${pane}`, p.zoomed ? icons.unzoom : icons.zoom, "pane.zoom", { pane }))
        .child(this.button(t, `ph-x-${pane}`, icons.close, "pane.close", { pane })));
  }
}
