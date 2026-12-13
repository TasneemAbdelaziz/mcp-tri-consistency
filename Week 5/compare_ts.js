const path = require('node:path');
const fs = require('node:fs');
const { execFileSync } = require('node:child_process');
const { Analyzer, Repo } = require('../detector/ts/effects');
const { BottomUp } = require('./bottom_up');
const cases = require('./ts_cases.json');
const key = t => JSON.stringify([t.file, t.line, t.tool]);
const rules = t => [...new Set(t.inconsistencies_lenient.map(i => i.rule))].sort();
const hit = (t, r) => t.effects.some(e => r.targets.some(([file, line, category]) =>
  e.file === file && e.line === line && e.category === category));
for (const sha of new Set(cases.map(c => c.sha))) {
  const folder = path.resolve(process.argv[2], sha);
  const git = (...args) => execFileSync('git', ['-C', folder, ...args], { encoding: 'utf8' }).trim();
  if (git('rev-parse', 'HEAD') !== sha || git('status', '--porcelain')) throw Error(folder);
  const repo = new Repo(folder);
  const baseline = new Analyzer(repo, 3).analyze();
  const deeper = new Analyzer(repo, 7).analyze();
  const current = new BottomUp(repo).analyze();
  for (const row of cases.filter(c => c.sha === sha)) {
    const summarize = tools => {
      const matches = tools.filter(t => key(t) === key(row));
      if (matches.length !== 1) return { matches: matches.length };
      const tool = matches[0];
      const extra = tool.inconsistencies_lenient.filter(i => !rules(baseline.find(t => key(t) === key(row))).includes(i.rule));
      return { witnesses: extra.map(i => i.witness), entry: !!tool.entry, rules: rules(tool), cited: row.targets.length ? hit(tool,row) : null,
        maxDepth: Math.max(-1, ...tool.effects.map(e => e.path.length)) };
    };
    console.log(JSON.stringify({ id: row.case, baseline: summarize(baseline), k7: summarize(deeper), bottomUp: summarize(current) }));
  }
}
