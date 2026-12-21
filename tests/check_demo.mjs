// Run after scripts/export_demo.py. Validate every holdout row and both branches.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { infer } from "../frontend/app.js";
const model = JSON.parse(readFileSync(process.argv[2] || "dist/demo.json"));
let maxError = 0,
  mismatched = 0;
for (const [, , ac, expected, ir, t, m, bad] of model.rows) {
  const r = infer(model, [ir, t, m, ac]);
  if (r.is_anomaly !== bad) mismatched++;
  maxError = Math.max(maxError, Math.abs(r.expected_ac_power - expected));
}
console.log({ rows: model.rows.length, mismatched, maxError });
assert.equal(model.rows.length, 7722);
assert.equal(mismatched, 0);
assert.ok(maxError < 0.00501);
const sample = infer(model, [0.8, 30, 45, 200]);
assert.equal(sample.expected_ac_power, 1014.67);
assert.ok(Math.abs(sample.anomaly_score + 1.9861078231264706e-5) < 1e-10);
