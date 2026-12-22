// Derived from Herdr Desktop v0.1.21 defaults/mods/sheet-pane/main.js (Apache-2.0).
// Modified for herdr-pane-focus: Added title presets and token-based titles.

import { agents, home, spaces } from "herdr";
import { opt } from "./options.js";

function folder(cwd) {
  if (!cwd) return "";
  const h = home();
  return cwd === h ? "~" : cwd.startsWith(h + "/") ? "~" + cwd.slice(h.length) : cwd;
}

function agentName(p) {
  return (p.program?.agent && p.program.name) ||
    (p.terminal != null && agents().find(a => a.address === p.terminal)?.program?.name);
}

function tokenTitle(p, tokens, labels, title, directory, manualName) {
  const space = tokens.some(token => token === "space" || token === "tab")
    ? spaces().find(s => s.tabs.some(tab => tab.id === p.tab))
    : null;
  const values = tokens.map(token => {
    switch (token) {
      case "name": return p.name;
      case "program": return p.program?.name;
      case "agent": return agentName(p);
      case "title": return title;
      case "space": return space?.name;
      case "tab": return space?.tabs.find(tab => tab.id === p.tab)?.name;
      case "folder": return directory;
      case "branch": return p.branch;
      default: {
        if (typeof token !== "string" || !token.startsWith("label:")) return null;
        const key = token.slice(6);
        return p.terminal != null && labels && Object.hasOwn(labels, key) ? labels[key] : null;
      }
    }
  }).filter(Boolean);

  const primary = manualName || values[0] || "terminal";
  const remaining = manualName ? values : values.slice(1);
  return { primary, meta: remaining.filter(value => value !== primary).join(" · ") };
}

export function headerTitle(p, tokens, labels, preset) {
  // Unset program titles can be the terminal address.
  const title = p.title && p.title !== p.terminal && !/^t\d+$/.test(p.title) ? p.title : null;
  const directory = folder(p.cwd);
  const manualName = opt("manual_label_first") && p.name;
  if (tokens) return tokenTitle(p, tokens, labels, title, directory, manualName);

  const meta = p.branch ? `${directory} · ${p.branch}` : directory;
  const program = p.program?.name;
  if (preset === "agent_first") {
    const primary = manualName || agentName(p) || title || program || "terminal";
    const secondary = [p.name, title].find(value => value && value !== primary);
    return { primary, secondary, meta };
  }
  if (preset === "title_first") {
    return { primary: manualName || title || program || "terminal", meta };
  }

  const stockName = manualName || (preset === "stock" && p.name);
  const stockProgram = (p.program?.agent || p.program?.shell) && program;
  const primary = stockName || stockProgram || title || program || "terminal";
  switch (preset) {
    case "name_folder": return { primary, meta: directory };
    case "name_branch": return { primary, meta: p.branch || "" };
    case "name_only": return { primary, meta: "" };
    default: return { primary, meta };
  }
}
