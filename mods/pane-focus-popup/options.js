// herdr-pane-focus (Apache-2.0).

import { layoutOptions } from "herdr";

export const OPTIONS =
/* options:begin */
{
  "popup_corners": { "values": ["herdr", "square", "soft", "round"], "default": "herdr" },
  "popup_border": { "values": ["solid", "double", "dashed", "accent", "none"], "default": "solid" },
  "popup_size": { "values": ["small", "medium", "large", "wide", "tall"], "default": "medium" },
  "popup_mode": { "values": ["dialog", "window"], "default": "dialog" }
}
/* options:end */;

export function opt(key) {
  const v = layoutOptions()[key];
  const o = OPTIONS[key];
  return o.values.includes(v) ? v : o.default;
}
