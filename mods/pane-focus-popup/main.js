// herdr-pane-focus (Apache-2.0).

import { View, div, svg } from "gpui-kit";
import {
  checking, closeOverlay, exec, focused, hc, home, notify, openOverlay,
  props, setShared, shared, spaces, terminals, theme,
} from "herdr";
import { opt } from "./options.js";

const MOD = "pane-focus-popup";
const STATE = "pane_focus_popup";
const OWNER = "pane_focus_popup_owner";
const SIZES = {
  small: [560, 320],
  medium: [760, 440],
  large: [0.8, 0.75],
  wide: [0.9, 0.45],
  tall: [0.5, 0.85],
};
const RADII = { herdr: 8, square: 0, soft: 12, round: 18 };

function role(t, name, fallback) {
  return t[name] || fallback;
}

function popupLayout(address, cwd, gen, layout) {
  const t = theme();
  const background = role(t, "popup_background", "popover");
  const radius = RADII[opt("popup_corners")];
  const style = opt("popup_border");
  const color = style === "accent" ? "accent" : role(t, "popup_border", "border");
  const border = style === "none" ? null : { width: 1, color };
  const card = {
    type: "column",
    background,
    padding: 8,
    radius,
    border,
    shadow: "lg",
    children: [
      {
        type: "block",
        size: { px: 30 },
        content: { mod: MOD, props: { bar: true, terminal: address, cwd, gen, layout } },
      },
      { type: "block", size: { weight: 1 }, content: { terminal: address } },
    ],
  };
  if (style !== "double") return card;

  return {
    type: "column",
    background,
    padding: 2,
    radius,
    border,
    shadow: "lg",
    children: [
      { ...card, background: null, shadow: null, radius: Math.max(0, radius - 3) },
    ],
  };
}

function shortCwd(cwd) {
  const homeDir = home();
  const prefix = homeDir.replace(/[\\/]$/, "");
  if (cwd === homeDir) return "~";
  if (cwd.startsWith(prefix + "/") || cwd.startsWith(prefix + "\\")) {
    return "~" + cwd.slice(prefix.length);
  }
  return cwd;
}

function closePopup(state, overlay = state.overlay) {
  // Start the kill before closing the view. It can finish after the view closes.
  const killing = state.address && exec("hc", ["kill", state.address]).catch(() => {});
  if (overlay) closeOverlay(overlay);
  setShared(STATE, null);
  return killing;
}

// Each app home tags its popup shells with its own id, so cleanup never
// touches shells that another Desktop sharing the same core opened.
function ownerId() {
  const existing = shared(OWNER);
  if (typeof existing === "string" && /^[a-z0-9]{6,32}$/.test(existing)) return existing;
  const id = (Date.now().toString(36) + Math.random().toString(36).slice(2, 10)).slice(0, 32);
  setShared(OWNER, id);
  return id;
}

export default class TerminalPopup extends View {
  async launch(launcher) {
    if (checking() || this.closed) return;

    let address;
    try {
      const owner = ownerId();
      const state = shared(STATE);
      const activeAddress = state?.phase === "open" ? state.address : null;
      // A launch cancelled while its shell was starting can leave one behind.
      for (const terminal of terminals()) {
        if (terminal.labels?.[STATE] === owner && terminal.address !== activeAddress) {
          void hc(["kill", terminal.address]).catch(() => {});
        }
      }

      if (state?.phase === "open" || state?.phase === "opening") {
        closePopup(state);
        return;
      }

      const gen = Date.now();
      const layout = shared("layout");
      this.gen = gen;
      setShared(STATE, { phase: "opening", gen, layout });
      const space = spaces().find((entry) => entry.active);
      const cwd = (space?.machine === null ? focused()?.cwd : null) || home();
      // No program: the core starts the machine's own shell (PowerShell on Windows).
      const result = await hc([
        "run", "--json", "--bg", "--cwd", cwd, "--label", `${STATE}=${owner}`,
      ]);
      if (result.code !== 0) throw new Error("Could not start the shell");
      const started = JSON.parse(result.stdout);
      if (typeof started?.address !== "string" || !started.address) {
        throw new Error("The shell has no terminal address");
      }
      address = started.address;
      if (shared(STATE)?.gen !== gen) {
        void exec("hc", ["kill", address]).catch(() => {});
        return;
      }
      if (shared("layout") !== layout) {
        closePopup({ address });
        return;
      }

      const [width, height] = SIZES[opt("popup_size")];
      const overlay = openOverlay({
        kind: opt("popup_mode"),
        frame: "none",
        key: MOD,
        width,
        height,
        layout: popupLayout(address, cwd, gen, layout),
      });
      setShared(STATE, { phase: "open", gen, address, overlay, layout });
    } catch {
      if (address) void exec("hc", ["kill", address]).catch(() => {});
      if (shared(STATE)?.gen === this.gen && !this.closed) {
        setShared(STATE, null);
        notify({ title: "Could not open the terminal popup", level: "error" });
      }
    } finally {
      // A later mod.open can reuse the launcher id after this one has closed.
      if (!this.closed) closeOverlay(launcher);
    }
  }

  closeBar(bar) {
    if (checking()) return;
    const state = shared(STATE);
    if (state?.phase === "open" && state.gen === bar.gen) {
      return closePopup(state, bar.overlay);
    }
  }

  async close() {
    if (checking()) return;
    this.closed = true;
    const current = props();
    if (current?.bar) {
      await this.closeBar(current);
      return;
    }
    const state = shared(STATE);
    if (state?.phase === "opening" && state.gen === this.gen) {
      setShared(STATE, null);
    }
  }

  render(cx) {
    const current = props();
    if (current?.bar) return this.renderBar(current);
    if (!checking() && current?.overlay && !this.started) {
      this.started = true;
      cx.spawn(() => this.launch(current.overlay));
    }
    return div().size(0);
  }

  renderBar(bar) {
    const t = theme();
    const titleColor = role(t, "popup_title", t.foreground);
    return div().size_full().flex().items_center().gap(8).px(4)
      .when(opt("popup_border") === "dashed", (el) =>
        el.border_b(1).border_dashed().border_color(role(t, "popup_border", t.border)))
      .child(div().flex_none().text_size(13).font_semibold().text_color(titleColor).child("Terminal popup"))
      .child(div().flex_1().min_w(0).truncate().text_size(12).text_color(t.dim).child(shortCwd(bar.cwd)))
      .child(div().id("close-terminal-popup").size(24).flex_none().flex().items_center().justify_center()
        .rounded(4).text_color(t.muted).cursor_pointer()
        .hover((style) => style.bg(t.hover).text_color(titleColor))
        .accessibility_label("Close terminal popup").tooltip("Close terminal popup")
        .on_mouse_down("left", (_event, cx) => cx.stop_propagation())
        .on_click(() => { this.closeBar(bar); })
        .child(svg("mods/pane-focus-popup/icons/close.svg").size(14)));
  }
}
