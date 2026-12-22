// herdr-pane-focus (Apache-2.0).

import { div } from "gpui-kit";
import { layout } from "herdr";
import { opt } from "./options.js";

const transparent = "#00000000";

export function role(t, name, fallback) {
  return t[name] || fallback;
}

export function accentColor(t, mode, status, labels, settings) {
  if (mode === "labels" || mode === "both") {
    const key = settings?.accent_label || "accent";
    const value = labels && Object.hasOwn(labels, key) ? labels[key] : null;
    if (typeof value === "string" && value) {
      const overrides = settings?.accent_colors;
      if (overrides && Object.hasOwn(overrides, value) && typeof overrides[value] === "string" && overrides[value]) {
        const chosen = overrides[value];
        return Object.hasOwn(t, chosen) && t[chosen] ? t[chosen] : chosen;
      }
      if (Object.hasOwn(t, value) && t[value]) return t[value];
      if (/^#([0-9a-f]{6}|[0-9a-f]{8})$/i.test(value)) return value;

      let hash = 0;
      for (const char of value) {
        hash = (Math.imul(hash, 31) + char.codePointAt(0)) >>> 0;
      }
      return t["ansi" + (hash % 6 + 1)];
    }
  }
  if ((mode === "status" || mode === "both") &&
      (status === "working" || status === "blocked" || status === "done")) return t[status];
  return null;
}

function mainNode(node) {
  if (!node || node.id === "main") return node;
  for (const child of node.children ?? []) {
    const main = mainNode(child);
    if (main) return main;
  }
  return null;
}

export function terminalEdgeIsTop() {
  const mode = opt("pane_header_mode");
  if (mode === "bottom" || mode === "bottom_hover") return true;
  return mainNode(layout())?.content?.pane?.header?.position === "bottom";
}

function insetLayer(px) {
  return div().absolute().top(px).bottom(px).left(px).right(px);
}

function edgeLayer(top, height) {
  const line = div().absolute().left(0).right(0).h(height);
  return top ? line.top(0) : line.bottom(0);
}

function edgeBorder(el, top, color) {
  return (top ? el.border_t(1) : el.border_b(1)).border_color(color);
}

function tintColor(color) {
  if (/^#[0-9a-f]{3}$/i.test(color)) {
    return "#" + Array.from(color.slice(1), char => char + char).join("") + "24";
  }
  return /^#([0-9a-f]{6}|[0-9a-f]{8})$/i.test(color) ? color.slice(0, 7) + "24" : transparent;
}

export function drawCue(cue, color, edgeIsTop) {
  switch (cue) {
    case "bar": return div().absolute().left(0).top(0).bottom(0).w(3).bg(color);
    case "dot": return div().flex_none().size(6).rounded_full().bg(color);
    case "underline": return edgeLayer(edgeIsTop, 2).bg(color);
    case "tint": return insetLayer(0).bg(tintColor(color));
    case "frame": return insetLayer(2).rounded(6).border(1).border_color(color);
    default: return null;
  }
}

export function drawRule(rule, color, top) {
  if (rule === "rounded") return insetLayer(3).rounded(7).border(1).border_color(color);
  if (rule === "double") {
    const outer = edgeBorder(edgeLayer(top, 4).flex().flex_col(), top, color);
    const inner = edgeBorder(div().w_full().h(1).flex_none(), top, color);
    return (top ? outer.justify_end() : outer.justify_start()).child(inner);
  }
  const line = edgeBorder(edgeLayer(top, 1), top, color);
  return rule === "dashed" ? line.border_dashed() : line;
}
