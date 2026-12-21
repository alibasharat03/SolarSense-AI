// Usage: node hosting/build.mjs <export_demo output> <worker module>
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { resolve, dirname } from "node:path";
const [, , source, out] = process.argv;
const files = {};
for (const [name, type] of Object.entries({
  "index.html": "text/html",
  "app.css": "text/css",
  "app.js": "text/javascript",
  "demo.json": "application/json",
  "solar.svg": "image/svg+xml",
})) {
  files["/" + name] = [type, readFileSync(resolve(source, name), "utf8")];
}
const { notes } = JSON.parse(files["/demo.json"][1]);
const handler = readFileSync(new URL("./worker.mjs", import.meta.url), "utf8");
mkdirSync(dirname(out), { recursive: true });
writeFileSync(
  out,
  "const files = " +
    JSON.stringify(files) +
    ";\nconst notes = " +
    JSON.stringify(notes) +
    ";\n" +
    handler,
);
