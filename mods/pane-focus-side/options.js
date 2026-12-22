// herdr-pane-focus (Apache-2.0).

import { layoutOptions } from "herdr";

export const OPTIONS =
/* options:begin */
{
  "spaces_padding": { "values": ["stock", "none", "compact", "roomy", "wide"], "default": "stock" },
  "agents_padding": { "values": ["stock", "none", "compact", "roomy", "wide"], "default": "stock" },
  "popup_corners": { "values": ["herdr", "square", "soft", "round"], "default": "herdr" },
  "popup_border": { "values": ["solid", "double", "dashed", "accent", "none"], "default": "solid" },
  "sidebar_button": { "values": ["rail", "hide"], "default": "rail" },
  "space_marks": { "values": ["color", "letter"], "default": "color" },
  "helpers": { "values": ["show", "folded"], "default": "show" }
}
/* options:end */;

export function opt(key) {
  const v = layoutOptions()[key];
  const o = OPTIONS[key];
  return o.values.includes(v) ? v : o.default;
}
