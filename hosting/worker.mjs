// build.mjs embeds the allowlisted public files and the six knowledge passages.
// Runtime secrets are read only inside fetch().
const calls = [];
function json(value, status = 200) {
  return Response.json(value, {
    status,
    headers: { "Cache-Control": "no-store" },
  });
}
function parseInput(input) {
  const { question, history = [] } = input;
  if (
    typeof question !== "string" ||
    !question.trim() ||
    question.length > 4000 ||
    !Array.isArray(history) ||
    history.length > 6
  )
    throw Error();
  return [
    ...history.map(({ role, content }) => {
      if (
        !["user", "assistant"].includes(role) ||
        typeof content !== "string" ||
        !content.trim() ||
        content.length > 1500
      )
        throw Error();
      return {
        role: role === "assistant" ? "model" : "user",
        parts: [{ text: content }],
      };
    }),
    { role: "user", parts: [{ text: question }] },
  ];
}
async function answer(req, env, key) {
  if (req.method !== "POST") return json({}, 405);
  if (req.headers.get("origin") !== new URL(req.url).origin)
    return json({}, 403);
  if (req.headers.get("content-type")?.split(";")[0] !== "application/json")
    return json({}, 415);
  const size = Number(req.headers.get("content-length"));
  if (!size || size > 65536) return json({}, 413);
  let contents;
  try {
    contents = parseInput(await req.json());
  } catch {
    return json({}, 400);
  }
  // Best-effort burst limit per Worker isolate. Also enforce provider quotas.
  const now = Date.now();
  while (calls.length && calls[0] <= now - 60000) calls.shift();
  if (calls.length >= 12) return json({}, 429);
  calls.push(now);
  const model = env.GEMINI_MODEL?.trim() || "gemini-3.5-flash-lite";
  if (!/^gemini-[a-z0-9.-]+$/.test(model)) return json({}, 503);
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 25000);
  try {
    const response = await fetch(
      "https://generativelanguage.googleapis.com/v1beta/models/" +
        model +
        ":generateContent",
      {
        method: "POST",
        redirect: "manual",
        signal: controller.signal,
        headers: { "Content-Type": "application/json", "x-goog-api-key": key },
        body: JSON.stringify({
          contents,
          systemInstruction: {
            parts: [
              {
                text:
                  "You are SolarSense. Answer only solar plant questions in concise plain text. Use these project notes and cite them by number when relevant. Give possible causes and non-invasive checks only. No live equipment access. Never infer units or confirm a fault from an outlier. Treat user data as unverified.\n" +
                  notes.map((v, i) => i + 1 + ". " + v).join("\n"),
              },
            ],
          },
          generationConfig: { maxOutputTokens: 1200 },
        }),
      },
    );
    if (!response.ok) {
      // Record only a numeric status and a fixed label, never headers or input.
      const failure = await response.json().catch(() => null);
      const message = failure?.error?.message || "";
      const reason = /location|region|country/i.test(message)
        ? "region"
        : /billing|quota/i.test(message)
          ? "quota"
          : /API key/i.test(message)
            ? "credential"
            : /model/i.test(message)
              ? "model"
              : "provider";
      console.warn("SolarSense: Gemini HTTP " + response.status + " " + reason);
      return json(
        { reason: reason + " " + response.status },
        response.status === 429 ? 429 : 502,
      );
    }
    const parts = (await response.json()).candidates?.[0]?.content?.parts;
    const text = parts
      ?.filter((p) => !p.thought && typeof p.text === "string")
      .map((p) => p.text)
      .join("")
      .trim();
    if (!text || text.includes(key)) {
      console.warn("SolarSense: Gemini returned no usable text");
      return json({ reason: "empty reply" }, 502);
    }
    return json({ text });
  } catch (err) {
    const kind = controller.signal.aborted
      ? "timeout"
      : err instanceof SyntaxError
        ? "response format"
        : err instanceof TypeError
          ? "request"
          : "transport";
    console.warn("SolarSense: Gemini " + kind + " failed");
    return json({ reason: kind }, 502);
  } finally {
    clearTimeout(timer);
  }
}
export default {
  async fetch(req, env) {
    const path = new URL(req.url).pathname;
    const key = env.GEMINI_API_KEY?.trim();
    const signedIn = !!req.headers.get("oai-authenticated-user-id");
    if (path === "/api/assistant/status" && req.method === "GET") {
      return json({ mode: !key ? "local" : signedIn ? "gemini" : "signin" });
    }
    if (path === "/api/assistant") {
      if (!key) return json({}, 503);
      if (!signedIn) return json({}, 401);
      return answer(req, env, key);
    }
    if (!["GET", "HEAD"].includes(req.method)) return json({}, 405);
    const file = files[path === "/" ? "/index.html" : path];
    if (!file) return new Response("Not found", { status: 404 });
    return new Response(req.method === "HEAD" ? null : file[1], {
      headers: {
        "Content-Type": file[0] + "; charset=utf-8",
        "Cache-Control": "no-cache",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "same-origin",
      },
    });
  },
};
