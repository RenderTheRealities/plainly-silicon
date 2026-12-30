// Tiny Chrome DevTools helper for the Gemini thumbnail window (port 9222).
// usage: node cdp.mjs eval "<js expression>" | evalfile <file.js> | shot <out.png> | goto <url> | url
import fs from "node:fs";
const [cmd, arg] = process.argv.slice(2);
const list = await (await fetch("http://127.0.0.1:9222/json/list")).json();
const page = list.find(t => t.type === "page" && t.url.includes("gemini.google.com")) || list.find(t => t.type === "page");
if (!page) { console.log("no page tab"); process.exit(1); }
const ws = new WebSocket(page.webSocketDebuggerUrl);
let id = 0; const pending = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); if (pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
await new Promise(r => ws.onopen = r);
const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
if (cmd === "eval" || cmd === "evalfile") {
  const expr = cmd === "evalfile" ? fs.readFileSync(arg, "utf8") : arg;
  const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
  console.log(JSON.stringify(r.result?.result?.value ?? r.result?.exceptionDetails ?? r, null, 1));
} else if (cmd === "shot") {
  const r = await send("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync(arg, Buffer.from(r.result.data, "base64")); console.log("saved", arg);
} else if (cmd === "goto") {
  await send("Page.navigate", { url: arg }); console.log("ok");
} else if (cmd === "url") {
  console.log(page.url, "|", page.title);
}
ws.close();
