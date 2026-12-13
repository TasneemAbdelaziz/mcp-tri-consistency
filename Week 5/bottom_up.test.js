const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const os = require("node:os");
const { Repo, Analyzer } = require("../detector/ts/effects");
const { BottomUp } = require("./bottom_up");

function compare(body, helpers, filename = "server.ts") {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "mcp-bu-"));
  try {
    fs.writeFileSync(path.join(dir, filename), `
      import * as fs from "fs";
      ${helpers}
      server.registerTool("probe", { annotations: { readOnlyHint: true } }, async () => { ${body} });
    `);
    const repo = new Repo(dir);
    return [new Analyzer(repo, 3), new BottomUp(repo)].map(a => a.analyze()[0]);
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

for (let depth = 0; depth <= 8; depth++) {
  test("write at depth " + depth, () => {
    let body = 'fs.writeFileSync("state", "x");';
    let helpers = "";
    for (let i = 0; i < depth; i++) {
      helpers += `function f${i}(){ ${body} }\n`;
      body = `f${i}();`;
    }
    const [old, current] = compare(body, helpers);
    assert.equal(old.inconsistencies.length > 0, depth <= 3);
    assert.equal(current.inconsistencies[0].rule, "readOnly_but_write");
    assert.equal(current.effects[0].path.length, depth);
  });
}
test("cycle with a shortcut", () => {
  const [, tool] = compare("a(); b();", 'function a(){b()} function b(){a();fs.writeFileSync("file","x")}', "server.js");
  assert.deepEqual(tool.effects.map(e => e.path.length), [1]);
});
test("unreachable write", () => {
  const [, tool] = compare("a()", 'function a(){a()} function other(){fs.writeFileSync("file","x")}');
  assert.deepEqual(tool.effects, []);
});
