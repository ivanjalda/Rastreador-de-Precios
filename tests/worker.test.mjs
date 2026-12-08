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

// ---------- Motor 8 · cobros (Stripe, en seco) ----------
import { verifyStripe, stripeAction } from "../cloudflare/worker.js";
async function firma(body, secret, t) {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = [...new Uint8Array(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(`${t}.${body}`)))].map((b) => b.toString(16).padStart(2, "0")).join("");
  return `t=${t},v1=${sig}`;
}
const stripeReq = (body, sig) => new Request("https://w/stripe", { method: "POST", headers: { "Stripe-Signature": sig }, body });

test("stripe: firma correcta, incorrecta y caducada", async () => {
  const t = Math.floor(Date.now() / 1000);
  const b = '{"id":"evt_1"}';
  assert.equal(await verifyStripe(b, await firma(b, "whsec", t), "whsec"), true);
  assert.equal(await verifyStripe(b, await firma(b, "otra", t), "whsec"), false);
  assert.equal(await verifyStripe(b, await firma(b, "whsec", t - 1000), "whsec"), false);
});

test("stripe: apagado sin clave y pago → Premium → cancelación → Gratis", async () => {
  const e = env();
  assert.equal((await worker.fetch(stripeReq("{}", "t=1,v1=x"), e)).status, 503);
  e.STRIPE_WEBHOOK_SECRET = "whsec";
  await e.PZ_USERS.put("user:7", JSON.stringify(newUser(7, parseStart("abc_us_en"), "now")));
  const t = Math.floor(Date.now() / 1000);
  const pago = JSON.stringify({ id: "evt_a", type: "checkout.session.completed", data: { object: { payment_status: "paid", client_reference_id: "abc", subscription: "sub_9", amount_total: 499, currency: "usd" } } });
  assert.equal((await worker.fetch(stripeReq(pago, "t=1,v1=bad"), e)).status, 400);
  assert.equal((await worker.fetch(stripeReq(pago, await firma(pago, "whsec", t)), e)).status, 200);
  assert.equal((await e.PZ_USERS.get("user:7", "json")).plan, "premium");
  const baja = JSON.stringify({ id: "evt_b", type: "customer.subscription.deleted", data: { object: { id: "sub_9" } } });
  await worker.fetch(stripeReq(baja, await firma(baja, "whsec", t)), e);
  assert.equal((await e.PZ_USERS.get("user:7", "json")).plan, "free");
  assert.equal(stripeAction({ type: "invoice.paid", data: { object: {} } }).action, null);
});

test("stripe: paga antes de abrir el bot → Premium al hacer /start", async () => {
  const e = env(); e.STRIPE_WEBHOOK_SECRET = "whsec";
  const t = Math.floor(Date.now() / 1000);
  const pago = JSON.stringify({ id: "evt_c", type: "checkout.session.completed", data: { object: { payment_status: "paid", client_reference_id: "zzz" } } });
  await worker.fetch(stripeReq(pago, await firma(pago, "whsec", t)), e);
  await worker.fetch(tgReq("/start zzz_es_es", "S", 8), e);
  assert.equal((await e.PZ_USERS.get("user:8", "json")).plan, "premium");
});

// ---------- Asistente Zia · respaldo con IA (en seco) ----------
import { cleanQuestion, ZIA_FACTS } from "../cloudflare/worker.js";
const iaReq = (q, ip = "1.1.1.1") => new Request("https://w/ia", { method: "POST", headers: { "CF-Connecting-IP": ip }, body: JSON.stringify({ q, lang: "es" }) });

test("ia: apagada sin enlace AI, responde con AI y limita abusos", async () => {
  const e = env();
  assert.equal((await worker.fetch(iaReq("hola"), e)).status, 503);
  const vistos = [];
  e.AI = { async run(model, inp) { vistos.push(inp.messages[0].content); return { response: "Promozia no vende productos." }; } };
  const r = await (await worker.fetch(iaReq("¿Vendéis vosotros?"), e)).json();
  assert.equal(r.ok, true);
  assert.ok(vistos[0].includes("NO vende") && vistos[0].includes("español"));
  for (let i = 0; i < 9; i++) await worker.fetch(iaReq("x"), e);
  assert.equal((await worker.fetch(iaReq("x"), e)).status, 429);
  assert.equal(cleanQuestion("mira https://malo.com ya"), "mira [enlace] ya");
  assert.ok(ZIA_FACTS.includes("no des ninguno"));
});

// ---------- Alertas con precio máximo (Premium) ----------
import { parsePriceAlert } from "../cloudflare/worker.js";
test("precio máximo: se entiende, solo Premium y filtra", () => {
  assert.deepEqual(parsePriceAlert("PS5 <400"), { word: "PS5", max: 400 });
  assert.deepEqual(parsePriceAlert("ps5 hasta 399,99€"), { word: "ps5", max: 399.99 });
  assert.deepEqual(parsePriceAlert("tv under $300"), { word: "tv", max: 300 });
  assert.deepEqual(parsePriceAlert("iPhone 15"), { word: "iPhone 15", max: null });
  const free = newUser(1, parseStart("a_us_es"), "now");
  let r = handleCommand(free, "/alerta PS5 <400");
  assert.ok(r.reply.includes("Premium") && !(r.user.max || {}).ps5);
  const prem = newUser(2, parseStart("b_us_es"), "now"); prem.plan = "premium";
  r = handleCommand(prem, "/alerta PS5 <400");
  assert.equal(r.user.max.ps5, 400);
  const feeds = { offers: [
    { id: "x1", region: "us", title: "PS5 Slim", store: "Walmart", price: 449, currency: "USD", url: "u" },
    { id: "x2", region: "us", title: "PS5 Digital", store: "Target", price: 379, currency: "USD", url: "u" }] };
  const picked = pickForUser(r.user, feeds, "2026-12-08").items.map((x) => x.id);
  assert.deepEqual(picked, ["x2"]);
  r = handleCommand(r.user, "/quitar PS5");
  assert.equal(r.user.max.ps5, undefined);
});
