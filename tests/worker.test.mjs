// Pruebas en seco del bot de Telegram de Promozia (sin Telegram real ni Cloudflare real).
import test from "node:test";
import assert from "node:assert/strict";
import worker, { parseStart, newUser, handleCommand, pickForUser, formatItems } from "../cloudflare/worker.js";

function fakeKV() {
  const m = new Map();
  return { m,
    async get(k, t) { const v = m.get(k); return v == null ? null : (t === "json" ? JSON.parse(v) : v); },
    async put(k, v) { m.set(k, v); }, async delete(k) { m.delete(k); },
    async list({ prefix }) { return { keys: [...m.keys()].filter((k) => k.startsWith(prefix)).map((name) => ({ name })), list_complete: true }; } };
}
const sent = [];
globalThis.fetch = async (url, opt) => {
  if (String(url).includes("api.telegram.org")) { sent.push(JSON.parse(opt.body)); return new Response("{}", { status: 200 }); }
  if (String(url).includes("offers.json")) return new Response(JSON.stringify({ offers: [{ id: "o1", region: "es", title: "Consola PS5 Slim", store: "Amazon", price: 399.9, currency: "EUR", url: "https://x/1" }, { id: "o2", region: "us", title: "PS5 bundle", store: "Walmart", price: 449, currency: "USD", url: "https://x/2" }] }));
  if (String(url).includes("coupons.json")) return new Response(JSON.stringify({ items: [{ id: "c1", region: "es", title: "Cupón 10% Nike", store: "Nike", url: "https://x/3" }] }));
  return new Response(JSON.stringify({ items: [] }));
};
const env = () => ({ BOT_TOKEN: "T", WEBHOOK_SECRET: "S", OWNER_CHAT_ID: "99", PZ_USERS: fakeKV() });
const tgReq = (text, secret = "S", chat = 5) => new Request("https://w/tg", { method: "POST", headers: { "X-Telegram-Bot-Api-Secret-Token": secret }, body: JSON.stringify({ message: { chat: { id: chat, type: "private" }, text } }) });

test("start code parsing", () => {
  assert.deepEqual(parseStart("abc123_es_es"), { code: "abc123", region: "es", lang: "es" });
  assert.deepEqual(parseStart(""), { code: "", region: "us", lang: "en" });
});

test("free plan max 3 alerts and /baja", () => {
  let u = newUser(1, parseStart("x_es_es"), "now");
  for (const w of ["ps5", "nike", "cafe"]) u = handleCommand(u, "/alerta " + w).user;
  assert.equal(u.alerts.length, 3);
  const r = handleCommand(u, "/alerta lego");
  assert.match(r.reply, /3 alertas/);
  assert.equal(handleCommand(u, "/baja").deleted, true);
});

test("one digest per day for free users, only matching region", () => {
  const u = newUser(1, parseStart("x_es_es"), "now"); u.alerts = ["ps5", "nike"];
  const feeds = { offers: [{ id: "a", region: "es", title: "PS5", store: "Amazon", price: 1, currency: "EUR", url: "u" }, { id: "b", region: "us", title: "PS5", store: "W", url: "u" }], coupons: [{ id: "c", region: "es", title: "Nike 10%", store: "Nike", url: "u" }] };
  const r1 = pickForUser(u, feeds, "2026-12-07");
  assert.deepEqual(r1.items.map((x) => x.id), ["a", "c"]);
  assert.equal(pickForUser(r1.user, feeds, "2026-12-07").items.length, 0);
  assert.match(formatItems(u, r1.items), /1,00 €/);
});

test("webhook rejects bad secret and stores user privately in KV", async () => {
  const e = env();
  assert.equal((await worker.fetch(tgReq("/start q1_es_es", "BAD"), e)).status, 403);
  await worker.fetch(tgReq("/start q1_es_es"), e);
  await worker.fetch(tgReq("/alerta PS5"), e);
  const u = JSON.parse(e.PZ_USERS.m.get("user:5"));
  assert.equal(u.region, "es"); assert.deepEqual(u.alerts, ["ps5"]);
  sent.length = 0;
  await worker.scheduled({}, e);
  assert.equal(sent.length, 1); assert.match(sent[0].text, /PS5 Slim/); assert.doesNotMatch(sent[0].text, /Walmart/);
  await worker.fetch(tgReq("/baja"), e);
  assert.equal(e.PZ_USERS.m.has("user:5"), false);
});

test("contact form goes to owner chat with rate limit", async () => {
  const e = env(); sent.length = 0;
  const req = () => new Request("https://w/contact", { method: "POST", headers: { "CF-Connecting-IP": "1.2.3.4" }, body: JSON.stringify({ msg: "¿Dónde está mi cupón?", lang: "es" }) });
  assert.equal((await worker.fetch(req(), e)).status, 200);
  assert.equal(sent[0].chat_id, "99");
  assert.equal((await worker.fetch(req(), e)).status, 429);
});
