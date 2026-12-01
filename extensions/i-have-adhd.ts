import { existsSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import {
  getAgentDir,
  type ExtensionAPI,
  type ExtensionContext,
} from "@earendil-works/pi-coding-agent";
import {
  contextMessages,
  latestMarkerIsActive,
} from "./context-compat";

const EXTENSION_DIR = dirname(fileURLToPath(import.meta.url));
const SKILL_PATH = join(
  EXTENSION_DIR,
  "..",
  "skills",
  "i-have-adhd",
  "SKILL.md",
);
const STATE_ENTRY_TYPE = "i-have-adhd-state";
const RULES_MESSAGE_TYPE = "i-have-adhd-rules";
const DISABLED_MESSAGE_TYPE = "i-have-adhd-disabled";
const STATUS_KEY = "i-have-adhd";
const DISABLE_CONFIRMATION = "ADHD mode disabled.";
const STOP_PHRASES = new Set(["stop adhd mode", "normal mode"]);
const RULES_HEADER =
  'ADHD MODE ACTIVE. The ruleset below applies to every response until turned off. "stop adhd mode" or "normal mode" turns it off for this session.';
const DISABLED_NOTICE =
  "ADHD MODE OFF. Ignore the i-have-adhd ruleset injected earlier in this conversation and return to your default response style.";

type AdhdModeState = {
  enabled: boolean;
};

type AdhdConfig = {
  alwaysOn?: boolean;
  hideStatus?: boolean;
};

// OMP retains the extension instance across these transitions. Pi's type surface
// does not include all OMP event names; both runtimes accept named subscriptions.
type OmpSessionLifecycleAPI = {
  on(
    event: "session_switch" | "session_branch",
    handler: (event: unknown, ctx: ExtensionContext) => void,
  ): void;
};

function loadConfig(): AdhdConfig {
  try {
    return JSON.parse(
      readFileSync(join(getAgentDir(), "i-have-adhd.json"), "utf8"),
    );
  } catch {
    return {};
  }
}

function stripFrontmatter(content: string): string {
  return content
    .replace(
      /^---[^\S\r\n]*\r?\n[\s\S]*?\r?\n---[^\S\r\n]*(?:\r?\n|$)/,
      "",
    )
    .trim();
}

function loadRules(): string {
  let content: string;

  try {
    content = readFileSync(SKILL_PATH, "utf8");
  } catch (error) {
    const reason = error instanceof Error ? error.message : String(error);
    throw new Error(
      `Unable to load i-have-adhd rules from ${SKILL_PATH}: ${reason}`,
    );
  }

  const rules = stripFrontmatter(content);
  if (!rules) {
    throw new Error(`The i-have-adhd rules file is empty: ${SKILL_PATH}`);
  }

  return rules;
}

function getSavedState(ctx: ExtensionContext): boolean | undefined {
  let savedState: boolean | undefined;

  for (const entry of ctx.sessionManager.getBranch()) {
    if (entry.type !== "custom" || entry.customType !== STATE_ENTRY_TYPE) {
      continue;
    }

    const data = entry.data as Partial<AdhdModeState> | undefined;
    if (typeof data?.enabled === "boolean") {
      savedState = data.enabled;
    }
  }

  return savedState;
}

/**
 * Whether the rules are still live in the context the model actually receives.
 *
 * Only the newest marker counts: a later "disabled" notice cancels an earlier
 * ruleset, and compaction drops summarized entries so the ruleset has to be
 * injected again.
 */
function rulesAreInContext(ctx: ExtensionContext): boolean {
  return latestMarkerIsActive(
    contextMessages(ctx.sessionManager),
    RULES_MESSAGE_TYPE,
    DISABLED_MESSAGE_TYPE,
  );
}

export default function iHaveAdhdExtension(pi: ExtensionAPI) {
  const rules = loadRules();
  const alwaysOnFlag = join(getAgentDir(), ".i-have-adhd-always");
  const config = loadConfig();
  let enabled = false;
  let pendingContextRestore = false;

  const updateStatus = (ctx: ExtensionContext): void => {
    if (!enabled || config.hideStatus) {
      ctx.ui.setStatus(STATUS_KEY, undefined);
      return;
    }

    // ctx.ui.theme is undefined outside interactive mode (RPC/print web-ui
    // path) — fall back to plain text so session_start never throws.
    const theme = ctx.ui.theme as unknown as { fg?: (c: string, t: string) => string } | undefined;
    const dot = theme?.fg?.("success", "●") ?? "●";
    const label = theme?.fg?.("accent", "ADHD ON") ?? "ADHD ON";
    ctx.ui.setStatus(STATUS_KEY, `${dot} ${label}`);
  };

  /**
   * Keep the conversation in sync with the current mode, the way the Claude Code
   * SessionStart hook does: inject the ruleset once, never per request.
   */
  const contextSyncMessage = (ctx: ExtensionContext) => {
    const injected = rulesAreInContext(ctx);

    if (enabled && !injected) {
      return {
        customType: RULES_MESSAGE_TYPE,
        content: `${RULES_HEADER}\n\n${rules}`,
        display: false,
      };
    }

    if (!enabled && injected) {
      return {
        customType: DISABLED_MESSAGE_TYPE,
        content: DISABLED_NOTICE,
        display: false,
      };
    }
  };

  const syncContext = (ctx: ExtensionContext): void => {
    const message = contextSyncMessage(ctx);
    if (message) {
      pi.sendMessage(message, { triggerTurn: false });
    }
  };

  const restoreState = (ctx: ExtensionContext, deferContext = false): void => {
    const savedState = getSavedState(ctx);
    const enabledByDefault =
      pi.getFlag("adhd") === true ||
      config.alwaysOn === true ||
      existsSync(alwaysOnFlag);

    enabled = savedState ?? enabledByDefault;
    updateStatus(ctx);
    pendingContextRestore = deferContext;
    if (!deferContext) syncContext(ctx);
  };

  const setEnabled = (nextEnabled: boolean, ctx: ExtensionContext): void => {
    enabled = nextEnabled;
    pi.appendEntry(STATE_ENTRY_TYPE, { enabled } satisfies AdhdModeState);
    updateStatus(ctx);
    syncContext(ctx);
    ctx.ui.notify(`ADHD mode ${enabled ? "enabled" : "disabled"}`, "info");
  };

  pi.registerFlag("adhd", {
    description: "Start with ADHD-friendly output enabled",
    type: "boolean",
    default: false,
  });

  pi.registerCommand("i-have-adhd", {
    description: "Toggle ADHD-friendly output for this session",
    handler: async (args, ctx) => {
      const argument = args.trim().toLowerCase();

      if (argument === "") {
        setEnabled(!enabled, ctx);
        return;
      }

      if (argument === "on") {
        setEnabled(true, ctx);
        return;
      }

      if (argument === "off" || argument === "stop") {
        setEnabled(false, ctx);
        return;
      }

      ctx.ui.notify("Usage: /i-have-adhd [on|off]", "warning");
    },
  });

  pi.on("input", async (event, ctx) => {
    const input = event.text.trim().toLowerCase();

    // Keep the built-in skill command working as an alias without letting Pi
    // expand a second copy of the same rules into the conversation.
    if (input === "/skill:i-have-adhd") {
      setEnabled(true, ctx);
      return { action: "handled" };
    }

    if (enabled && STOP_PHRASES.has(input)) {
      setEnabled(false, ctx);

      if (ctx.hasUI) {
        return { action: "handled" };
      }

      return {
        action: "transform",
        text: `Reply with exactly: ${DISABLE_CONFIRMATION}`,
      };
    }

    return { action: "continue" };
  });

  pi.on("session_start", async (_event, ctx) => restoreState(ctx));
  pi.on("session_tree", async (_event, ctx) => restoreState(ctx));
  const ompLifecycle = pi as unknown as OmpSessionLifecycleAPI;
  // OMP restores a previously captured live-message snapshot AFTER these events.
  // Sending here would persist a marker that the next prompt never receives.
  ompLifecycle.on("session_switch", (_event, ctx) => restoreState(ctx, true));
  ompLifecycle.on("session_branch", (_event, ctx) => restoreState(ctx, true));
  pi.on("before_agent_start", async (_event, ctx) => {
    if (!pendingContextRestore) return;
    const message = contextSyncMessage(ctx);
    if (!message) {
      pendingContextRestore = false;
      return;
    }
    // The runtime adds this to the prompt and persists it on delivery. Keep the
    // pending flag until delivery is acknowledged: preparation can be abandoned.
    return { message };
  });
  pi.on("message_end", async (event) => {
    if (!pendingContextRestore || event.message.role !== "custom") return;
    const expectedMarker = enabled ? RULES_MESSAGE_TYPE : DISABLED_MESSAGE_TYPE;
    if (event.message.customType === expectedMarker) {
      // OMP can notify before persistence flushes. The delivered message itself
      // confirms restoration, so same-turn compaction may now re-inject rules.
      pendingContextRestore = false;
    }
  });
  pi.on("session_compact", async (_event, ctx) => {
    // Compaction may occur after before_agent_start but before its message lands.
    // The pending return path supplies the marker without queuing a second copy.
    if (!pendingContextRestore) syncContext(ctx);
  });
}
