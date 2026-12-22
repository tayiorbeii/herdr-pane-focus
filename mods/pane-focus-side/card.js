// herdr-pane-focus (Apache-2.0).

import { div } from "gpui-kit";
import { openOverlay } from "herdr";
import { opt } from "./options.js";

const RADII = { square: 0, soft: 12, round: 18 };

function role(t, name, fallback) {
  return t[name] || fallback;
}

export function openMenu(spec) {
  const corners = opt("popup_corners");
  // Keep the card's corners paired with the frame selected when the popup opens.
  return openOverlay(corners === "herdr" ? spec : {
    ...spec,
    frame: "none",
    props: { ...spec.props, corners },
  });
}

export function menuCard(t, corners, renderContent) {
  const radius = Object.hasOwn(RADII, corners) ? RADII[corners] : undefined;
  if (radius === undefined) return renderContent(t.popover);

  const background = role(t, "popup_background", t.popover);
  const border = opt("popup_border");
  const line = border === "accent" ? t.accent : role(t, "popup_border", t.border);
  const content = renderContent(background);
  const card = div().w_full().min_h(0).rounded(radius).overflow_hidden().bg(background).shadow_lg()
    .when(border !== "none", el => el.border(1).border_color(line))
    .when(border === "dashed", el => el.border_dashed());
  if (border === "double") {
    return card.p(2).child(div().rounded(Math.max(0, radius - 3)).overflow_hidden()
      .border(1).border_color(line).child(content));
  }
  return card.child(content);
}
