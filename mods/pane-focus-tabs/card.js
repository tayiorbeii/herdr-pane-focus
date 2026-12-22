// herdr-pane-focus (Apache-2.0).
import { v_flex } from "gpui-base";
import { opt, role } from "./options.js";

const RADII = { square: 0, soft: 12, round: 18 };

export function menuOverlay(spec) {
  if (opt("popup_corners") === "herdr") return spec;
  const border = opt("popup_border");
  // Leave room for the card around the menu's existing content height.
  const extraHeight = border === "double" ? 8 : border === "none" ? 0 : 2;
  return { ...spec, frame: "none", height: spec.height + extraHeight };
}

export function menuCard(t, renderContent) {
  const corners = opt("popup_corners");
  if (corners === "herdr") return renderContent(t.popover);

  const radius = RADII[corners];
  const background = role(t, "popup_background", t.popover);
  const border = opt("popup_border");
  const ink = border === "accent" ? role(t, "accent", t.border) : role(t, "popup_border", t.border);
  const card = v_flex().w_full().min_h(0).rounded(radius).overflow_hidden().bg(background).shadow_lg()
    .when(border !== "none", el => el.border_1().border_color(ink))
    .when(border === "dashed", el => el.border_dashed());
  const content = renderContent(background);
  if (border === "double") {
    return card.p(2).child(v_flex().min_h(0).rounded(Math.max(0, radius - 3))
      .border_1().border_color(ink).child(content));
  }
  return card.child(content);
}
