// Loaded into every Node process of the server (NODE_OPTIONS=--require). With NODE_V8_COVERAGE
// set, SIGUSR2 writes the block coverage collected since the last signal and resets the counters
// (v8.takeCoverage), so the harness gets one coverage file per tool call.
const fs = require("fs");
const v8 = require("v8");
const dir = process.env.ORACLE_COV_PIDS;
if (process.env.NODE_V8_COVERAGE && dir) {
  try { fs.mkdirSync(dir, { recursive: true }); fs.writeFileSync(`${dir}/${process.pid}`, "node"); } catch (e) {}
  process.on("SIGUSR2", () => { try { v8.takeCoverage(); fs.writeFileSync(`${dir}/${process.pid}.ack`, String(Date.now())); } catch (e) {} });
}
