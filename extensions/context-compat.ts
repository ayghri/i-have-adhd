export type ContextMessageMarker = Readonly<{
  type?: string;
  role?: string;
  customType?: string;
  message?: Readonly<{ role?: string }>;
}>;

type CompatibleSessionManager = {
  buildSessionContext?: () =>
    | { messages: readonly ContextMessageMarker[] }
    | Promise<{ messages: readonly ContextMessageMarker[] }>;
  buildContextEntries?: () =>
    | readonly ContextMessageMarker[]
    | Promise<readonly ContextMessageMarker[]>;
};

export async function contextMessages(
  sessionManager: unknown,
): Promise<readonly ContextMessageMarker[]> {
  // Context inspection is advisory. If a runtime changes its session-manager
  // API or temporarily cannot build context, report "not present" so the
  // caller can safely re-inject the rules instead of breaking session startup.
  if (sessionManager === null || typeof sessionManager !== "object") {
    return [];
  }

  const compatible = sessionManager as CompatibleSessionManager;

  try {
    if (typeof compatible.buildSessionContext === "function") {
      const messages = (await compatible.buildSessionContext()).messages;
      return Array.isArray(messages) ? messages : [];
    }

    if (typeof compatible.buildContextEntries === "function") {
      const entries = await compatible.buildContextEntries();
      return Array.isArray(entries) ? entries : [];
    }
  } catch {
    return [];
  }

  return [];
}

/**
 * Whether a run has already added its messages. Entries that can precede the
 * first run, such as custom messages and shell output, do not count.
 */
export function conversationHasStarted(
  messages: readonly ContextMessageMarker[],
): boolean {
  return messages.some((entry) => {
    const role = entry.message?.role ?? entry.role;
    return role === "system" || role === "user" || entry.type === "compaction";
  });
}

export function latestMarkerIsActive(
  messages: readonly ContextMessageMarker[],
  activeType: string,
  disabledType: string,
): boolean {
  let active = false;

  for (const message of messages) {
    if (message.role !== "custom" && message.type !== "custom_message") {
      continue;
    }

    if (message.customType === activeType) {
      active = true;
    } else if (message.customType === disabledType) {
      active = false;
    }
  }

  return active;
}
