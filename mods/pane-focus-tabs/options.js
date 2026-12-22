// herdr-pane-focus (Apache-2.0).
import { layoutOptions } from "herdr";

export const OPTIONS =
/* options:begin */
{
  "active_tab": {
    "values": ["sheet", "accent", "raised", "contrast", "outline", "theme"],
    "default": "sheet"
  },
  "popup_corners": {
    "values": ["herdr", "square", "soft", "round"],
    "default": "herdr"
  },
  "popup_border": {
    "values": ["solid", "double", "dashed", "accent", "none"],
    "default": "solid"
  },
  "sidebar_button": {
    "values": ["rail", "hide"],
    "default": "rail"
  }
}
/* options:end */;

export function opt(key) {
  const v = layoutOptions()[key];
  const o = OPTIONS[key];
  return o.values.includes(v) ? v : o.default;
}

export function role(t, name, fallback) {
  return t[name] || fallback;
}
