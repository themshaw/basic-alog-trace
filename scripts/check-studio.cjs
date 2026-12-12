const fs = require("node:fs"),
  path = require("node:path"),
  assert = require("node:assert/strict");
// Run from the project root, with the isolated app listening on 4318.
// --cached is for replaying captured frames after frontend-only edits.
const root = path.join(__dirname, "..");
process.chdir(root);
const ts = require(path.resolve("web/node_modules/typescript"));
require.extensions[".tsx"] = require.extensions[".ts"] = (m, file) =>
  m._compile(
    ts.transpileModule(fs.readFileSync(file, "utf8"), {
      compilerOptions: {
        module: ts.ModuleKind.CommonJS,
        target: ts.ScriptTarget.ES2022,
        jsx: ts.JsxEmit.ReactJSX,
        esModuleInterop: true,
      },
    }).outputText,
    file,
  );
const lib = (name) =>
  require(path.resolve("web/src/animation/" + name + ".ts"));
const { createElement } = require(path.resolve("web/node_modules/react"));
const { renderToStaticMarkup } = require(
  path.resolve("web/node_modules/react-dom/server"),
);
const { default: Cover, lessonDescription } = require(
  path.resolve("web/src/components/LessonCover.tsx"),
);
const { sceneModel, visualFrame } = lib("scene-model"),
  { minimumCanvasWidth, minimumCanvasHeight } = lib("scene-layout"),
  { predictionFor, observations } = lib("prediction"),
  { reverseModel, reverseGeometry } = lib("reverse-model"),
  { treeSource } = lib("tree-layout");
let report = {
  courses: 0,
  frames: 0,
  diagrams: 0,
  predictions: 0,
  problemsWithPrediction: 0,
  openQuestions: 0,
  errors: [],
};
const cache = path.join(root, ".cache/studio-verification");
const dir = path.join(cache, "traces");
const files = fs
  .readdirSync("content/problems")
  .filter((f) => f.endsWith(".json"));
const readLesson = (file) =>
  JSON.parse(fs.readFileSync("content/problems/" + file));
async function capture(remaining) {
  while (remaining.length) {
    const file = remaining.shift();
    const p = readLesson(file);
    const url = "http://127.0.0.1:4318/api/trace/" + encodeURIComponent(p.id);
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ input: p.defaultInput }),
      signal: AbortSignal.timeout(35000),
    });
    if (!res.ok)
      throw new Error(file + " " + res.status + " " + (await res.text()));
    const trace = await res.json();
    assert(trace.frames.length > 1 && !trace.truncated, file);
    fs.writeFileSync(path.join(dir, file), JSON.stringify(trace));
  }
}
async function main() {
  if (
    process.argv.length > 3 ||
    (process.argv[2] && process.argv[2] !== "--cached")
  )
    throw Error("Usage: node scripts/check-studio.cjs [--cached]");
  if (process.argv[2] !== "--cached") {
    fs.mkdirSync(dir, { recursive: true });
    const remaining = [...files];
    await Promise.all([capture(remaining), capture(remaining)]);
  }
  const drawings = new Set();
  for (const file of files) {
    const p = readLesson(file),
      t = JSON.parse(fs.readFileSync(path.join(dir, file)));
    assert(t.frames.length > 1 && !t.truncated, file);
    const svg = renderToStaticMarkup(createElement(Cover, { problem: p }));
    assert(svg.startsWith("<svg") && !/NaN|undefined|Infinity/.test(svg), file);
    drawings.add(svg);
    assert.equal(lessonDescription(p), p.description.split("\n")[0], file);
    report.courses++;
    let choices = 0;
    for (const [i, f] of t.frames.entries()) {
      const context = {
        problemId: p.id,
        topic: p.topic,
        input: p.defaultInput,
        step: i,
        previous: t.frames[i - 1],
      };
      try {
        const frame = visualFrame(t.frames, i, p.id);
        assert(f.line > 0 && f.line <= t.code.split("\n").length);
        if (p.order >= 10000) {
          const { array, matrix, active, cell } = f.state;
          for (const k of active || []) {
            assert(
              Number.isInteger(k) && k >= 0 && k < array.length,
              "active index " + k,
            );
          }
          if (cell) {
            const [r, c] = cell;
            assert(
              matrix?.[r]?.[c] !== undefined,
              "unknown matrix cell " + cell,
            );
          }
        }
        observations(f, context.previous);
        report.frames++;
        const q = predictionFor(p.id, t, i);
        if (q) {
          assert(
            !/NaN|undefined/.test(
              [q.question, q.reason, ...q.options].join(" "),
            ),
            q.question,
          );
          assert(
            q.options.length >= 2 &&
              new Set(q.options).size === q.options.length &&
              q.options.includes(q.answer),
            "options " + JSON.stringify(q),
          );
          report.predictions++;
          choices++;
        } else if (i !== t.frames.length - 1) report.openQuestions++;
        for (const viewport of [350, 770]) {
          if (p.number === 206) {
            const nodes = reverseModel(frame, context.previous).entries;
            const { width, box, x } = reverseGeometry(
              viewport,
              nodes.map((n) => n.value),
            );
            assert(
              width >= viewport &&
                box > 0 &&
                x(-1) >= 0 &&
                x(nodes.length) <= width,
            );
            report.diagrams++;
            continue;
          }
          const src =
            p.visualization === "tree" && treeSource(frame.state, p.id, i);
          const state = src?.state || frame.state,
            kind = src?.kind || p.visualization;
          const w = minimumCanvasWidth(state, viewport, context, kind),
            h = Math.max(330, minimumCanvasHeight(state, kind, w, context));
          const model = sceneModel(frame.state, p.visualization, w, h, context);
          for (const item of [
            ...model.cells,
            ...model.labels,
            ...model.links,
            ...(model.shapes || []),
          ]) {
            for (const [k, x] of Object.entries(item))
              if (typeof x === "number")
                assert(Number.isFinite(x), "nonfinite " + k);
            if (item.width !== undefined)
              assert(
                item.width > 0 && item.height > 0,
                "dimensions " + item.id,
              );
            if (item.text)
              assert(
                !item.text.includes("undefined"),
                "invalid label " + item.text,
              );
          }
          report.diagrams++;
        }
      } catch (e) {
        report.errors.push([file, i, e.message]);
      }
    }
    if (choices) report.problemsWithPrediction++;
  }
  report.distinctCovers = drawings.size;
  fs.writeFileSync(
    path.join(cache, "model-results.json"),
    JSON.stringify(report, null, 2),
  );
  console.log(
    { ...report, errors: report.errors.slice(0, 10) },
    "failures:",
    report.errors.length,
  );
  assert.equal(report.courses, 1000);
  assert.equal(report.problemsWithPrediction, report.courses);
  assert.equal(report.distinctCovers, report.courses);
  assert.equal(report.errors.length, 0);
}
main().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
