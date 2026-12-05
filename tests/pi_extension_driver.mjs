// Usage: node pi_extension_driver.mjs <extension.ts> <step>...
// Steps: "start" (session_start), "cmd:<args>" (/i-have-adhd <args>),
// "input:<text>" (a user message). Prints {"sent": [...], "results": [...]}.
//
// Loads the Pi/OMP extension without Pi installed. The test places a stub
// @earendil-works/pi-coding-agent package next to the extension, and Node's
// built-in type stripping runs the TypeScript source directly.
import { register } from 'node:module';
import { pathToFileURL } from 'node:url';

// Pi's loader resolves "./context-compat" without an extension; Node does not.
register(
  'data:text/javascript,' +
    encodeURIComponent(`
export async function resolve(specifier, context, next) {
  try {
    return await next(specifier, context);
  } catch (error) {
    if (specifier.startsWith('.') && !/\\.[cm]?[jt]s$/.test(specifier)) {
      return next(specifier + '.ts', context);
    }
    throw error;
  }
}`),
);

const [extensionPath, ...steps] = process.argv.slice(2);
const { default: extension } = await import(pathToFileURL(extensionPath).href);

// A minimal session: sent messages land in the model context and appended
// entries in the branch, so the extension sees its own earlier writes.
const contextMessages = [];
const branch = [];
const sent = [];
const commands = new Map();
const handlers = new Map();

const pi = {
  registerFlag() {},
  registerCommand: (name, definition) => commands.set(name, definition),
  on: (event, handler) => handlers.set(event, handler),
  getFlag: () => false,
  appendEntry: (customType, data) => branch.push({ type: 'custom', customType, data }),
  sendMessage: (message) => {
    sent.push({ customType: message.customType, content: message.content });
    contextMessages.push({ role: 'custom', customType: message.customType });
  },
};

const ctx = {
  hasUI: false,
  ui: { setStatus() {}, notify() {}, theme: { fg: (_color, text) => text } },
  sessionManager: {
    getBranch: () => branch,
    buildSessionContext: () => ({ messages: contextMessages }),
  },
};

extension(pi);

const results = [];
for (const step of steps) {
  const [kind, ...rest] = step.split(':');
  const value = rest.join(':');
  if (kind === 'start') {
    results.push((await handlers.get('session_start')({}, ctx)) ?? null);
  } else if (kind === 'cmd') {
    results.push((await commands.get('i-have-adhd').handler(value, ctx)) ?? null);
  } else if (kind === 'input') {
    results.push((await handlers.get('input')({ text: value }, ctx)) ?? null);
  } else {
    throw new Error(`Unknown step: ${step}`);
  }
}

process.stdout.write(JSON.stringify({ sent, results }));
