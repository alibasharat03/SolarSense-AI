// Run after building the Worker. No Google calls or real credentials.
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
const worker = (await import(pathToFileURL(resolve(process.argv[2])))).default;
const origin = "https://example.test";
const path = "/api/assistant";
const key = "server-only-fixture";
const env = { GEMINI_API_KEY: key };
const visitor = { "oai-authenticated-user-id": "visitor" };
const request = (p, headers = {}, config = env) =>
  worker.fetch(new Request(origin + p, { headers }), config);
const status = async (...args) =>
  (await (await request(path + "/status", ...args)).json()).mode;
assert.equal(await status({}, {}), "local");
assert.equal(await status(), "signin");
assert.equal(await status(visitor), "gemini");
for (const p of [
  "/",
  "/index.html",
  "/app.js",
  "/app.css",
  "/solar.svg",
  "/demo.json",
]) {
  const response = await request(p);
  assert.equal(response.status, 200);
  assert.ok(!(await response.text()).includes(key));
}
assert.equal((await request("/.env")).status, 404);
const query = {
  question: "What causes shading?",
  history: [
    { role: "user", content: "Dust?" },
    { role: "assistant", content: "It may reduce output." },
  ],
};
function post(payload = query, headers = visitor, config = env) {
  const body = JSON.stringify(payload);
  return worker.fetch(
    new Request(origin + path, {
      method: "POST",
      body,
      headers: {
        origin,
        "Content-Type": "application/json",
        "Content-Length": String(Buffer.byteLength(body)),
        ...headers,
      },
    }),
    config,
  );
}
globalThis.fetch = async () => {
  throw Error("Unexpected external call");
};
assert.equal((await post(query, visitor, {})).status, 503);
assert.equal((await post(query, {})).status, 401);
assert.equal(
  (await post(query, { ...visitor, origin: "https://other.test" })).status,
  403,
);
assert.equal((await post({ question: " ".repeat(5) })).status, 400);
assert.equal((await post({ question: "a".repeat(4001) })).status, 400);
assert.equal(
  (await post({ ...query, history: [{ role: "system", content: "x" }] }))
    .status,
  400,
);
assert.equal((await post({ question: "a".repeat(66000) })).status, 413);
globalThis.fetch = async (url, init) => {
  assert.equal(
    url,
    "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
  );
  assert.equal(init.headers["x-goog-api-key"], key);
  assert.equal(init.redirect, "manual");
  const body = JSON.parse(init.body);
  assert.ok(body.systemInstruction.parts[0].text.includes("Partial shading"));
  assert.deepEqual(
    body.contents.map((m) => m.role),
    ["user", "model", "user"],
  );
  return Response.json({
    candidates: [
      {
        content: {
          parts: [{ thought: true, text: "private" }, { text: "Test answer" }],
        },
      },
    ],
  });
};
assert.deepEqual(await (await post()).json(), { text: "Test answer" });
for (const code of [302, 400, 403, 429, 500]) {
  globalThis.fetch = async () => new Response(key, { status: code });
  const r = await post();
  assert.equal(r.status, code === 429 ? 429 : 502);
  assert.ok(!(await r.text()).includes(key));
}
globalThis.fetch = async () => Response.json({ candidates: [] });
assert.equal((await post()).status, 502);
globalThis.fetch = async () => {
  throw Error(key);
};
assert.equal((await post()).status, 502);
for (let i = 0; i < 4; i++) await post();
assert.equal((await post()).status, 429);
console.log(
  "Worker assets, status, identity, origin, request limits, Gemini payload, redaction and throttling passed.",
);
