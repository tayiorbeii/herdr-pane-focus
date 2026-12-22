// herdr-pane-focus (Apache-2.0).

import { layoutOptions } from "herdr";

export const OPTIONS =
/* options:begin */
{
  "header_title": { "values": ["stock", "name_folder", "name_branch", "agent_first", "title_first", "name_only"], "default": "stock" },
  "manual_label_first": { "values": [true, false], "default": true },
  "header_focus_cue": { "values": ["none", "bar", "dot", "underline", "tint", "frame"], "default": "none" },
  "header_accents": { "values": ["off", "labels", "status", "both"], "default": "off" },
  "header_rule": { "values": ["none", "solid", "double", "dashed", "rounded"], "default": "none" },
  "header_resting_text": { "values": ["stock", "soft", "faint", "quiet"], "default": "stock" },
  "header_type": { "values": ["stock", "small", "large", "bold", "light"], "default": "stock" },
  "pane_header_mode": { "values": ["layout", "bottom", "hover", "bottom_hover"], "default": "layout" }
}
/* options:end */;

export function opt(key) {
  const v = layoutOptions()[key];
  const o = OPTIONS[key];
  return o.values.includes(v) ? v : o.default;
}
