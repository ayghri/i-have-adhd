import {
  contextMessages,
  conversationHasStarted,
  latestMarkerIsActive,
} from "../extensions/context-compat";

const ACTIVE = "i-have-adhd-rules";
const DISABLED = "i-have-adhd-disabled";

function assert(condition: unknown, message: string): asserts condition {
  if (!condition) {
    throw new Error(message);
  }
}

async function main(): Promise<void> {
  const ompMessages = [{ role: "custom", customType: ACTIVE }];
  const ompManager = {
    buildSessionContext: () => ({ messages: ompMessages }),
    buildContextEntries: () => {
      throw new Error("Pi fallback must not run when OMP API is available");
    },
  };
  assert(
    (await contextMessages(ompManager)) === ompMessages,
    "OMP session-context messages were not returned",
  );

  const piEntries = [{ type: "custom_message", customType: ACTIVE }];
  assert(
    (await contextMessages({ buildContextEntries: () => piEntries })) ===
      piEntries,
    "Pi context entries were not returned",
  );

  // Newer OMP keeps session bodies on disk, so these reads return Promises.
  assert(
    (await contextMessages({
      buildSessionContext: async () => ({ messages: ompMessages }),
    })) === ompMessages,
    "Promised OMP session-context messages were not returned",
  );

  assert(
    (await contextMessages({
      buildContextEntries: async () => piEntries,
    })) === piEntries,
    "Promised Pi context entries were not returned",
  );

  assert(
    (await contextMessages({})).length === 0,
    "Unsupported session managers must fail open",
  );

  assert(
    (
      await contextMessages({
        buildSessionContext: () => {
          throw new Error("temporary context failure");
        },
      })
    ).length === 0,
    "Context failures must fail open",
  );

  assert(
    (
      await contextMessages({
        buildSessionContext: async () => {
          throw new Error("temporary async context failure");
        },
      })
    ).length === 0,
    "Rejected context reads must fail open",
  );

  assert(
    latestMarkerIsActive(
      [
        { role: "custom", customType: ACTIVE },
        { role: "custom", customType: DISABLED },
        { role: "custom", customType: ACTIVE },
      ],
      ACTIVE,
      DISABLED,
    ),
    "OMP marker ordering was not preserved",
  );

  assert(
    !latestMarkerIsActive(
      [
        { type: "custom_message", customType: ACTIVE },
        { type: "custom_message", customType: DISABLED },
      ],
      ACTIVE,
      DISABLED,
    ),
    "Pi marker ordering was not preserved",
  );

  assert(
    !latestMarkerIsActive(
      [
        { role: "user", customType: ACTIVE },
        { type: "message", customType: ACTIVE },
      ],
      ACTIVE,
      DISABLED,
    ),
    "Ordinary messages must not activate the rules",
  );

  assert(
    !conversationHasStarted([
      { type: "custom", customType: "state" },
      { type: "custom_message", customType: ACTIVE },
      { role: "custom", customType: ACTIVE },
      { type: "message", message: { role: "bashExecution" } },
    ]),
    "Entries that can precede the first run must not start the conversation",
  );

  for (const entry of [
    { type: "message", message: { role: "system" } },
    { role: "user" },
    { type: "compaction" },
  ]) {
    assert(
      conversationHasStarted([entry]),
      `A started conversation was not detected: ${JSON.stringify(entry)}`,
    );
  }

  console.log("Pi/OMP context compatibility checks passed");
}

main().catch((error: unknown) => {
  throw error;
});
