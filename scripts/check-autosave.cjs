// Executes actual Practice/Notes source with controlled hooks, timers and slow saves.
// This is a focused logic regression, not a browser or React DOM integration test.
// Run from any directory: node scripts/check-autosave.cjs
const fs = require("node:fs"),
  vm = require("node:vm"),
  assert = require("node:assert/strict"),
  path = require("node:path");
const repoRoot = path.resolve(__dirname, "..");
const ts = require(path.join(repoRoot, "web/node_modules/typescript"));
const queueModule = { exports: {} };
const queueSource = ts.transpileModule(
  fs.readFileSync(path.join(repoRoot, "web/src/persistence.ts"), "utf8"),
  {
    compilerOptions: {
      module: ts.ModuleKind.CommonJS,
      target: ts.ScriptTarget.ES2022,
    },
  },
).outputText;
vm.runInNewContext(queueSource, {
  module: queueModule,
  exports: queueModule.exports,
});
const { SaveQueue } = queueModule.exports;
const flush = async () => {
  for (let i = 0; i < 24; i++) await Promise.resolve();
};
function createHarness(kind, initial = "A") {
  const hooks = [],
    effects = [],
    timers = new Map(),
    pending = new Map(),
    requests = [],
    queue = new SaveQueue();
  let cursor = 0,
    timerId = 0,
    root,
    persisted = initial;
  const problem = { id: "test", starterCode: "START", parameters: [] };
  const save = (id, patch) =>
    queue.enqueue(
      id,
      () =>
        new Promise((resolve) => {
          const value = patch.draft ?? patch.note;
          requests.push({
            value,
            release: () => {
              persisted = value;
              resolve();
            },
          });
        }),
    );
  const app = {
    progress: { test: { draft: initial, note: initial, draftSaved: true } },
    save,
    refresh: async () => {},
    toast: () => {},
  };
  const react = {
    lazy: () => "GoEditor",
    Suspense: "Suspense",
    useRef: (value) => {
      const i = cursor++;
      return hooks[i] ?? (hooks[i] = { current: value });
    },
    useState: (value) => {
      const i = cursor++;
      if (!(i in hooks))
        hooks[i] = typeof value === "function" ? value() : value;
      return [
        hooks[i],
        (v) => {
          hooks[i] = typeof v === "function" ? v(hooks[i]) : v;
        },
      ];
    },
    useEffect: (fn, deps) => {
      const i = cursor++,
        old = hooks[i];
      if (!old || deps.some((x, j) => !Object.is(x, old.deps[j]))) {
        effects.push(() => {
          old?.cleanup?.();
          hooks[i] = { deps, cleanup: fn() };
        });
      }
    },
    useCallback: (fn, deps) => {
      const i = cursor++,
        old = hooks[i];
      if (!old || deps.some((x, j) => !Object.is(x, old.deps[j])))
        hooks[i] = { deps, fn };
      return hooks[i].fn;
    },
  };
  const jsx = {
    jsx: (type, props) => ({ type, props }),
    jsxs: (type, props) => ({ type, props }),
  };
  const sourcePath =
    kind === "draft" ? "components/Practice.tsx" : "pages/Workspace.tsx";
  let source = fs.readFileSync(
    path.join(repoRoot, "web/src", sourcePath),
    "utf8",
  );
  if (kind === "note") source += "\nexport {Notes};";
  const code = ts.transpileModule(source, {
    compilerOptions: {
      module: ts.ModuleKind.CommonJS,
      jsx: ts.JsxEmit.ReactJSX,
      target: ts.ScriptTarget.ES2022,
    },
  }).outputText;
  const mod = { exports: {} };
  vm.runInNewContext(code, {
    module: mod,
    exports: mod.exports,
    require: (n) =>
      n === "react"
        ? react
        : n === "react/jsx-runtime"
          ? jsx
          : n === "../state"
            ? { useApp: () => app }
            : n === "../persistence"
              ? {
                  pendingText: (id, field) => pending.get(id + field) ?? null,
                  stageText: (id, field, value) =>
                    pending.set(id + field, value),
                  clearText: (id, field, value) => {
                    if (pending.get(id + field) === value)
                      pending.delete(id + field);
                  },
                }
              : n === "../animation/scene-model"
                ? { display: JSON.stringify }
                : n === "../api"
                  ? { api: {} }
                  : {},
    setTimeout: (fn) => {
      timers.set(++timerId, fn);
      return timerId;
    },
    clearTimeout: (id) => timers.delete(id),
    console,
  });
  function render() {
    cursor = 0;
    root = (kind === "draft" ? mod.exports.default : mod.exports.Notes)(
      kind === "draft" ? { problem } : { id: "test" },
    );
    while (effects.length) effects.shift()();
  }
  function find(node, type) {
    if (!node || typeof node !== "object") return null;
    if (node.type === type) return node;
    for (const child of [node.props?.children].flat(Infinity)) {
      const x = find(child, type);
      if (x) return x;
    }
    return null;
  }
  const control = () => find(root, kind === "draft" ? "GoEditor" : "textarea");
  function change(value) {
    control().props.onChange(kind === "draft" ? value : { target: { value } });
    render();
  }
  function fire() {
    const all = [...timers.values()];
    timers.clear();
    all.forEach((fn) => fn());
  }
  function unmount() {
    for (const h of hooks) h?.cleanup?.();
  }
  render();
  return {
    change,
    fire,
    unmount,
    render,
    requests,
    get value() {
      return control().props.value;
    },
    get persisted() {
      return persisted;
    },
    get timers() {
      return timers.size;
    },
    get pending() {
      return pending.get("test" + kind);
    },
  };
}
(async () => {
  for (const kind of ["draft", "note"])
    for (const exit of [false, true]) {
      const h = createHarness(kind);
      h.change("B");
      h.fire();
      await flush();
      assert.equal(h.requests[0].value, "B");
      h.change("A");
      if (exit) h.unmount();
      h.requests.shift().release();
      await flush();
      if (!exit) {
        h.fire();
        await flush();
      }
      assert.equal(h.requests[0].value, "A");
      h.requests.shift().release();
      await flush();
      if (!exit) h.render();
      assert.equal(h.persisted, "A");
      assert.equal(h.pending, undefined);
      assert.equal(h.value, "A");
      console.log(
        "PASS",
        kind,
        exit ? "unmount during save" : "undo while save in flight",
      );
    }
  const blank = createHarness("draft", "");
  assert.equal(blank.value, "");
  console.log("PASS intentionally saved empty draft remains empty");
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
