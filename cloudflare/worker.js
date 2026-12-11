/*
 * Promozia — bot de Telegram con alertas PERSONALES para cada suscriptor (Cloudflare Worker, gratis).
 *
 * Qué hace:
 *  1. POST /tg       → Telegram (webhook). /start <código> da de alta al usuario en privado;
 *                       /alerta <palabra> añade una alerta; /alertas las lista; /quitar <palabra>;
 *                       /region es|us; /baja borra todos sus datos.
 *  2. Cada 3 horas (cron) lee https://promozia.com/data/offers.json, coupons.json y free.json
 *     y manda a cada usuario solo lo que coincide con SUS alertas.
 *       · Gratis: hasta 3 alertas y 1 resumen al día.
 *       · Premium: alertas ilimitadas, en cada vuelta y con precio máximo
 *         (/alerta PS5 <400 → solo avisa si cuesta 400 o menos).
 *  3. POST /contact  → el chat de la web pasa aquí las dudas que no sabe resolver y llegan
 *                       al Telegram del equipo (OWNER_CHAT_ID).
 *  5. POST /ia       → respaldo con IA del asistente Zia de la web (Cloudflare Workers AI, gratis).
 *                       Solo se usa cuando Zia no sabe la respuesta. Responde SOLO sobre Promozia con
 *                       los datos de abajo, en el idioma de la persona, y si no lo sabe lo dice y
 *                       ofrece pasar la duda a una persona. Apagado sin el enlace «AI» en Cloudflare.
 *
 *  4. POST /stripe   → MOTOR 8 (ventas y cobros). Stripe avisa de un pago firmado y el plan del
 *                       suscriptor pasa a Premium; si cancela, vuelve a Gratis. Comprueba la firma
 *                       (STRIPE_WEBHOOK_SECRET) y está APAGADO mientras esa clave no exista.
 *                       No crea productos, precios ni enlaces de pago: solo escucha.
 *                       El enlace de pago (cuando el dueño lo apruebe) lleva
 *                       ?client_reference_id=<código de la web>, el mismo del /start del bot.
 *
 * Privacidad: los datos (chat de Telegram, alertas, plan) se guardan SOLO en Cloudflare KV
 * (espacio privado PZ_USERS). Nunca en el repositorio público.
 *
 * Configuración en Cloudflare (la hace el dueño o Claude con su permiso):
 *  - Variables secretas: BOT_TOKEN, WEBHOOK_SECRET, OWNER_CHAT_ID (y STRIPE_WEBHOOK_SECRET para cobrar)
 *  - Espacio KV enlazado con el nombre PZ_USERS
 *  - Disparador cron: "13 0-23/3 * * *" (cada 3 horas)
 *  - Webhook: https://api.telegram.org/bot<BOT_TOKEN>/setWebhook?url=<worker>/tg&secret_token=<WEBHOOK_SECRET>
 */

const SITE = "https://promozia.com";
const FREE_MAX_ALERTS = 3;

const TXT = {
  es: {
    hi: "👋 ¡Bienvenido a Promozia!\n\nTe avisaré en privado cuando aparezca una oferta, un cupón o una muestra gratis de lo que tú busques.\n\nEscribe /alerta y una palabra. Ejemplos:\n/alerta PS5\n/alerta Nike\n/alerta café\n\nPlan gratis: hasta 3 alertas y un resumen al día.\n/alertas — ver tus alertas\n/region us — ofertas de EE. UU. (o /region es)\n/baja — borrar tus datos",
    added: (w, n, max) => `✅ Alerta guardada: «${w}» (${n}${max ? "/" + max : ""}).`,
    limit: "Has llegado a las 3 alertas del plan gratis. Quita una con /quitar <palabra> o pásate a Premium en promozia.com.",
    list: (a) => (a.length ? "🔔 Tus alertas:\n• " + a.join("\n• ") : "Aún no tienes alertas. Escribe /alerta y una palabra."),
    removed: (w) => `🗑️ Alerta quitada: «${w}».`,
    region: (r) => `🌍 Ahora recibes ofertas de ${r === "us" ? "EE. UU." : "España"}.`,
    premiumOn: "⭐ ¡Ya eres Premium! Alertas ilimitadas y avisos en cada vuelta, no solo una vez al día. Gracias por apoyar Promozia.",
    bye: "Tus datos se han borrado. ¡Hasta pronto! Puedes volver cuando quieras desde promozia.com.",
    maxOn: (w, n) => `💎 Precio máximo: te aviso de «${w}» solo si cuesta ${n} o menos.`,
    maxPrem: "💎 El precio máximo es de Premium. De momento te aviso de todas las ofertas de esa palabra.",
    help: "Escribe /alerta y una palabra (por ejemplo /alerta iPhone). Con Premium, añade un precio máximo: /alerta PS5 <400. /alertas para verlas, /baja para borrar tus datos.",
    digest: "📡 Promozia · tus alertas de hoy",
    see: "Ver",
  },
  en: {
    hi: "👋 Welcome to Promozia!\n\nI'll message you privately when a deal, coupon or free sample shows up for whatever you're looking for.\n\nType /alert and a word. Examples:\n/alert PS5\n/alert Nike\n/alert coffee\n\nFree plan: up to 3 alerts and one daily digest.\n/alerts — see your alerts\n/region es — deals from Spain (or /region us)\n/stop — delete your data",
    added: (w, n, max) => `✅ Alert saved: «${w}» (${n}${max ? "/" + max : ""}).`,
    limit: "You've reached the 3 alerts of the free plan. Remove one with /remove <word> or go Premium at promozia.com.",
    list: (a) => (a.length ? "🔔 Your alerts:\n• " + a.join("\n• ") : "You have no alerts yet. Type /alert and a word."),
    removed: (w) => `🗑️ Alert removed: «${w}».`,
    region: (r) => `🌍 You'll now get deals from ${r === "us" ? "the USA" : "Spain"}.`,
    premiumOn: "⭐ You're Premium now! Unlimited alerts and updates every round, not just once a day. Thanks for supporting Promozia.",
    bye: "Your data has been deleted. See you soon! You can come back anytime from promozia.com.",
    maxOn: (w, n) => `💎 Price cap: I'll alert you about «${w}» only at ${n} or less.`,
    maxPrem: "💎 Price caps are a Premium feature. For now I'll alert you about every deal for that word.",
    help: "Type /alert and a word (e.g. /alert iPhone). With Premium, add a price cap: /alert PS5 <400. /alerts to see them, /stop to delete your data.",
    digest: "📡 Promozia · your alerts today",
    see: "See",
  },
};

const norm = (s) => String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");

export function parseStart(payload) {
  // código enviado por la web: <codigo>_<region>_<idioma>
  const [code = "", region = "us", lang = "en"] = String(payload || "").split("_");
  return {
    code: code.replace(/[^a-z0-9]/gi, "").slice(0, 24),
    region: region === "es" ? "es" : "us",
    lang: lang === "es" ? "es" : "en",
  };
}

export function newUser(chatId, start, now) {
  return { chat: chatId, code: start.code, region: start.region, lang: start.lang, plan: "free", alerts: [], sent: [], last_digest: "", created: now };
}

/* Aplica un comando de Telegram a un usuario. Devuelve {user, reply, deleted} */
export function handleCommand(user, text) {
  const t = TXT[user.lang] || TXT.en;
  const [cmdRaw, ...rest] = String(text || "").trim().split(/\s+/);
  const cmd = cmdRaw.toLowerCase().replace(/@.*$/, "");
  const arg = rest.join(" ").trim().slice(0, 40);
  const isPrem = user.plan === "premium";
  if (["/alerta", "/alert"].includes(cmd)) {
    if (!arg) return { user, reply: t.help };
    const pa = parsePriceAlert(arg);
    const w = norm(pa.word);
    if (!w) return { user, reply: t.help };
    if (!user.alerts.includes(w)) {
      if (!isPrem && user.alerts.length >= FREE_MAX_ALERTS) return { user, reply: t.limit };
      user.alerts.push(w);
    }
    user.max = user.max || {};
    if (pa.max != null && isPrem) user.max[w] = pa.max;
    else delete user.max[w];
    let reply = t.added(pa.word, user.alerts.length, isPrem ? 0 : FREE_MAX_ALERTS);
    if (pa.max != null) reply += "\n" + (isPrem ? t.maxOn(pa.word, pa.max) : t.maxPrem);
    return { user, reply };
  }
  if (["/alertas", "/alerts"].includes(cmd)) return { user, reply: t.list(user.alerts) };
  if (["/quitar", "/remove"].includes(cmd)) {
    const w = norm(arg);
    user.alerts = user.alerts.filter((a) => a !== w);
    if (user.max) delete user.max[w];
    return { user, reply: t.removed(arg) };
  }
  if (cmd === "/region") {
    user.region = norm(arg) === "es" ? "es" : "us";
    return { user, reply: t.region(user.region) };
  }
  if (["/idioma", "/language"].includes(cmd)) {
    user.lang = norm(arg).startsWith("es") ? "es" : "en";
    return { user, reply: (TXT[user.lang]).help };
  }
  if (["/baja", "/stop"].includes(cmd)) return { user: null, reply: t.bye, deleted: true };
  return { user, reply: t.help };
}

/* Elige qué mandar a un usuario en esta vuelta. Devuelve {items, user} */
/* «PS5 <400», «ps5 max 400», «ps5 hasta 400€», «ps5 under $400» → {word:"PS5", max:400}.
   Sin marca de precio («iPhone 15») es solo una palabra. */
export function parsePriceAlert(arg) {
  const m = String(arg || "").match(/^(.*?)\s*(?:<=?|≤|max\.?|máx\.?|hasta|menos de|under|below|up to)\s*[$€]?\s*(\d+(?:[.,]\d{1,2})?)\s*(?:€|\$|eur|usd|dólares|dolares|euros)?\s*$/i)
    || String(arg || "").match(/^(.*?)\s+(?:[$€]\s*(\d+(?:[.,]\d{1,2})?)|(\d+(?:[.,]\d{1,2})?)\s*(?:€|\$|eur|usd|euros|dólares|dolares))\s*$/i);
  if (!m || !m[1].trim()) return { word: String(arg || "").trim(), max: null };
  const n = parseFloat(String(m[2] || m[3]).replace(",", "."));
  return { word: m[1].trim(), max: n > 0 ? n : null };
}

export function pickForUser(user, feeds, today) {
  const isPrem = user.plan === "premium";
  if (!user.alerts.length) return { items: [], user };
  if (!isPrem && user.last_digest === today) return { items: [], user };
  const sent = new Set(user.sent || []);
  const pool = []
    .concat((feeds.offers || []).map((o) => ({ id: o.id, region: o.region, text: o.title, extra: o.store, price: o.price, cur: o.currency, url: o.url, kind: "🔥" })))
    .concat((feeds.coupons || []).map((c) => ({ id: c.id, region: c.region, text: c.title, extra: c.store, url: c.url, kind: "🏷️" })))
    .concat((feeds.free || []).map((f) => ({ id: f.id, region: f.region, text: f.title, extra: f.source, url: f.url, kind: "🎁" })));
  const max = (isPrem && user.max) || {};
  const fits = (x, a) => norm(x.text + " " + x.extra).includes(a) && (max[a] == null || (x.price != null && x.price <= max[a]));
  const items = pool.filter((x) => x.region === user.region && !sent.has(x.id) && user.alerts.some((a) => fits(x, a)));
  const chosen = items.slice(0, isPrem ? 10 : 5);
  if (chosen.length) {
    user.sent = [...chosen.map((x) => x.id), ...(user.sent || [])].slice(0, 300);
    if (!isPrem) user.last_digest = today;
  }
  return { items: chosen, user };
}

export function formatItems(user, items) {
  const t = TXT[user.lang] || TXT.en;
  const money = (p, c) => (p == null ? "" : ` — ${c === "EUR" ? p.toFixed(2).replace(".", ",") + " €" : "$" + p.toFixed(2)}`);
  return t.digest + "\n\n" + items.map((x) => `${x.kind} ${x.text}${money(x.price, x.cur)} · ${x.extra}\n${t.see}: ${x.url}`).join("\n\n") + `\n\n${SITE}`;
}

async function tg(env, method, body) {
  return fetch(`https://api.telegram.org/bot${env.BOT_TOKEN}/${method}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
}

const cors = { "Access-Control-Allow-Origin": SITE, "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type" };

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/evento" || url.pathname === "/resumen") return c16Analitica(request, env, url, env.PZ_USERS, "https://promozia.com");
    if (request.method === "OPTIONS") return new Response(null, { headers: cors });
    if (url.pathname === "/health") return new Response("ok");
    if (url.pathname === "/stripe" && request.method === "POST") return stripeWebhook(request, env);
    if (url.pathname === "/ia" && request.method === "POST") return askAI(request, env);

    if (url.pathname === "/tg" && request.method === "POST") {
      if (request.headers.get("X-Telegram-Bot-Api-Secret-Token") !== env.WEBHOOK_SECRET) return new Response("no", { status: 403 });
      const upd = await request.json();
      const msg = upd.message;
      if (!msg || !msg.chat || msg.chat.type !== "private") return new Response("ok");
      const key = "user:" + msg.chat.id;
      const text = msg.text || "";
      let user = await env.PZ_USERS.get(key, "json");
      if (text.startsWith("/start")) {
        const start = parseStart(text.split(" ")[1]);
        user = user || newUser(msg.chat.id, start, new Date().toISOString());
        if (start.code && (await env.PZ_USERS.get("prem:" + start.code))) user.plan = "premium"; // pagó antes de abrir el bot
        await env.PZ_USERS.put(key, JSON.stringify(user));
        await tg(env, "sendMessage", { chat_id: msg.chat.id, text: (TXT[user.lang] || TXT.en).hi });
        return new Response("ok");
      }
      if (!user) user = newUser(msg.chat.id, parseStart(""), new Date().toISOString());
      const r = handleCommand(user, text);
      if (r.deleted) await env.PZ_USERS.delete(key);
      else await env.PZ_USERS.put(key, JSON.stringify(r.user));
      await tg(env, "sendMessage", { chat_id: msg.chat.id, text: r.reply });
      return new Response("ok");
    }

    if (url.pathname === "/contact" && request.method === "POST") {
      const ip = request.headers.get("CF-Connecting-IP") || "x";
      const rl = "rl:" + ip;
      if (await env.PZ_USERS.get(rl)) return new Response("slow down", { status: 429, headers: cors });
      await env.PZ_USERS.put(rl, "1", { expirationTtl: 120 });
      const b = await request.json().catch(() => ({}));
      const msg = String(b.msg || "").slice(0, 1200);
      if (!msg.trim()) return new Response("empty", { status: 400, headers: cors });
      await tg(env, "sendMessage", { chat_id: env.OWNER_CHAT_ID, text: `💬 Promozia · duda de un cliente (${b.lang || "?"}/${b.region || "?"})\n\n${msg}\n\nPágina: ${String(b.page || "").slice(0, 200)}\nResponder a: info@promozia.com` });
      return new Response("ok", { headers: cors });
    }
    return new Response("Promozia", { status: 404 });
  },

  async scheduled(event, env) {
    const get = (p) => fetch(`${SITE}/data/${p}?v=${Date.now()}`).then((r) => r.json()).catch(() => ({}));
    const [o, c, f] = await Promise.all([get("offers.json"), get("coupons.json"), get("free.json")]);
    const feeds = { offers: o.offers || [], coupons: c.items || [], free: f.items || [] };
    const today = new Date().toISOString().slice(0, 10);
    let cursor;
    do {
      const page = await env.PZ_USERS.list({ prefix: "user:", cursor });
      for (const k of page.keys) {
        const user = await env.PZ_USERS.get(k.name, "json");
        if (!user) continue;
        const r = pickForUser(user, feeds, today);
        if (!r.items.length) continue;
        const res = await tg(env, "sendMessage", { chat_id: user.chat, text: formatItems(user, r.items), disable_web_page_preview: true });
        if (res.status === 403) await env.PZ_USERS.delete(k.name); // el usuario bloqueó el bot
        else await env.PZ_USERS.put(k.name, JSON.stringify(r.user));
      }
      cursor = page.list_complete ? null : page.cursor;
    } while (cursor);
  },
};

// ================= MOTOR 8 · VENTAS, SUSCRIPCIONES Y COBROS (solo escucha a Stripe) =================
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");

/* Comprueba la cabecera Stripe-Signature (t=...,v1=...) con HMAC-SHA256. Tolerancia: 5 minutos. */
export async function verifyStripe(body, header, secret, nowSec = Math.floor(Date.now() / 1000)) {
  if (!secret || !header) return false;
  const parts = Object.fromEntries(String(header).split(",").map((p) => p.split("=")).filter((p) => p.length === 2).map(([k, v]) => [k.trim(), v.trim()]));
  const v1s = String(header).split(",").filter((p) => p.trim().startsWith("v1=")).map((p) => p.trim().slice(3));
  const t = Number(parts.t);
  if (!t || !v1s.length || Math.abs(nowSec - t) > 300) return false;
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const want = hex(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(`${t}.${body}`)));
  return v1s.some((v) => v.length === want.length && [...v].reduce((d, ch, i) => d | (ch.charCodeAt(0) ^ want.charCodeAt(i)), 0) === 0);
}

/* Traduce un evento de Stripe a una acción: {action: "premium"|"free"|"failed"|null, code, sub} */
export function stripeAction(ev) {
  const o = (ev && ev.data && ev.data.object) || {};
  const clean = (c) => String(c || "").replace(/[^a-z0-9]/gi, "").slice(0, 24);
  if (ev.type === "checkout.session.completed" && (o.payment_status === "paid" || o.payment_status === "no_payment_required"))
    return { action: "premium", code: clean(o.client_reference_id), sub: o.subscription || "", amount: o.amount_total, currency: o.currency };
  if (ev.type === "customer.subscription.deleted") return { action: "free", code: "", sub: o.id || "" };
  if (ev.type === "invoice.payment_failed") return { action: "failed", code: "", sub: o.subscription || "" };
  return { action: null };
}

async function findUserByCode(kv, code) {
  let cursor;
  do {
    const page = await kv.list({ prefix: "user:", cursor });
    for (const k of page.keys) {
      const u = await kv.get(k.name, "json");
      if (u && u.code === code) return { key: k.name, user: u };
    }
    cursor = page.list_complete ? null : page.cursor;
  } while (cursor);
  return null;
}

async function stripeWebhook(request, env) {
  if (!env.STRIPE_WEBHOOK_SECRET) return new Response("cobro apagado", { status: 503 });
  const body = await request.text();
  if (!(await verifyStripe(body, request.headers.get("Stripe-Signature"), env.STRIPE_WEBHOOK_SECRET))) return new Response("firma no válida", { status: 400 });
  const ev = JSON.parse(body);
  if (await env.PZ_USERS.get("ev:" + ev.id)) return new Response("ok"); // ya procesado
  await env.PZ_USERS.put("ev:" + ev.id, "1", { expirationTtl: 60 * 60 * 24 * 7 });
  const a = stripeAction(ev);
  const owner = (text) => (env.OWNER_CHAT_ID && env.BOT_TOKEN ? tg(env, "sendMessage", { chat_id: env.OWNER_CHAT_ID, text }) : null);
  if (a.action === "premium") {
    if (a.code) {
      if (a.sub) await env.PZ_USERS.put("sub:" + a.sub, a.code);
      const found = await findUserByCode(env.PZ_USERS, a.code);
      if (found) {
        found.user.plan = "premium";
        await env.PZ_USERS.put(found.key, JSON.stringify(found.user));
        const t = TXT[found.user.lang] || TXT.en;
        await tg(env, "sendMessage", { chat_id: found.user.chat, text: t.premiumOn });
      } else await env.PZ_USERS.put("prem:" + a.code, "1");
    }
    const amt = a.amount != null ? ` · ${(a.amount / 100).toFixed(2)} ${String(a.currency || "").toUpperCase()}` : "";
    await owner(`💶 Promozia · nueva suscripción Premium${amt}${a.code ? "" : " (sin código de usuario: revisar en Stripe)"}`);
  } else if (a.action === "free" && a.sub) {
    const code = await env.PZ_USERS.get("sub:" + a.sub);
    if (code) {
      await env.PZ_USERS.delete("prem:" + code);
      const found = await findUserByCode(env.PZ_USERS, code);
      if (found) { found.user.plan = "free"; await env.PZ_USERS.put(found.key, JSON.stringify(found.user)); }
    }
    await owner("ℹ️ Promozia · una suscripción Premium se ha cancelado; ese usuario vuelve al plan gratis.");
  } else if (a.action === "failed") {
    await owner("⚠️ Promozia · un cobro de Premium ha fallado; Stripe lo reintentará solo.");
  }
  return new Response("ok");
}

// ================= ASISTENTE ZIA · respaldo con IA (solo datos de Promozia) =================
export const ZIA_FACTS = `Eres Zia, la asistente de Promozia (promozia.com), de Community16 LLC (Albuquerque, NM, EE. UU.).
Tono: cercano, positivo, breve (máximo 3 frases), sin inventar nada.
Hechos (lo ÚNICO que sabes):
- Promozia busca el mejor precio real, cupones y muestras gratis en más de 130 tiendas fiables de EE. UU. y España, cada 3 horas.
- Promozia NO vende, no envía ni cobra productos: el cliente compra en la tienda, con su pago, envío, devolución y garantía. Para pedidos, hay que escribir a la tienda.
- El % de ahorro se calcula contra la media real de 90 días, no contra el precio tachado.
- Solo se muestran tiendas con datos legales, opiniones reales, pago protegido, devoluciones de 14 días o más y plazos reales.
- Plan Gratis: todas las ofertas, cupones y muestras; hasta 3 alertas personales en Telegram y un resumen al día.
- Premium: próximamente; alertas ilimitadas, avisos en cada vuelta y precio máximo por alerta (/alerta PS5 <400). Aún no tiene precio: no des ninguno.
- Privacidad: no se venden datos ni hay cookies de publicidad; política en promozia.com/privacy y /privacidad.
- Contacto: info@promozia.com.
Si te preguntan algo fuera de esto (precios concretos, stock, pedidos, temas ajenos), dilo con amabilidad y ofrece «Enviar a una persona». Nunca prometas descuentos ni precios.`;

export function cleanQuestion(q) {
  return String(q || "").replace(/[\u0000-\u001f]/g, " ").replace(/https?:\/\/\S+/g, "[enlace]").trim().slice(0, 300);
}

async function askAI(request, env) {
  const h = { ...cors, "Content-Type": "application/json" };
  if (!env.AI) return new Response(JSON.stringify({ ok: false, off: true }), { status: 503, headers: h });
  const ip = request.headers.get("CF-Connecting-IP") || "x";
  const rl = "ia:" + ip;
  const n = Number((await env.PZ_USERS.get(rl)) || 0);
  if (n >= 10) return new Response(JSON.stringify({ ok: false, slow: true }), { status: 429, headers: h });
  await env.PZ_USERS.put(rl, String(n + 1), { expirationTtl: 600 });
  let b = {};
  try { b = await request.json(); } catch (e) { /* vacío */ }
  const q = cleanQuestion(b.q);
  if (!q) return new Response(JSON.stringify({ ok: false }), { status: 400, headers: h });
  const lang = b.lang === "es" ? "español" : "English";
  try {
    const r = await env.AI.run("@cf/meta/llama-3.1-8b-instruct", {
      messages: [{ role: "system", content: ZIA_FACTS + `\nResponde en ${lang}.` }, { role: "user", content: q }],
      max_tokens: 180,
    });
    const text = String((r && r.response) || "").trim().slice(0, 600);
    return new Response(JSON.stringify({ ok: !!text, text }), { headers: h });
  } catch (e) {
    return new Response(JSON.stringify({ ok: false }), { status: 502, headers: h });
  }
}

// ================= ANALÍTICA ANÓNIMA CON CONSENTIMIENTO (kit Community16) =================
// Rutas: POST /evento (lo manda analitica.js solo si la persona pulsa «Aceptar») y
//        GET /resumen?dias=14 (solo con la clave ANALITICA_CLAVE; la lee el motor semanal).
// Guarda solo contadores por día en el espacio KV que ya tiene este worker (clave "an:AAAA-MM-DD").
// No guarda IP, ni cookies, ni datos personales, ni el texto que escribe nadie.
const C16_EVENTOS = ["pagina_vista", "registro", "clic_premium", "pago", "registro_abandonado"];
const C16_ORIGENES = ["directo", "buscador", "social", "otro", "interno"];

async function c16Analitica(req, env, url, kv, site) {
  const cors = { "Access-Control-Allow-Origin": site, "Access-Control-Allow-Methods": "POST, GET, OPTIONS", "Access-Control-Allow-Headers": "Content-Type, Authorization" };
  const fin = (txt, status) => new Response(txt, { status, headers: cors });
  if (!kv) return fin("sin almacenamiento", 503);
  if (url.pathname === "/evento" && req.method === "POST") {
    const origen = req.headers.get("Origin") || "";
    if (origen !== site && origen !== site.replace("://", "://www.")) return fin("no", 403);
    let b;
    try { b = JSON.parse((await req.text()).slice(0, 600)); } catch (e) { return fin("mal", 400); }
    if (!b || C16_EVENTOS.indexOf(b.e) < 0) return fin("mal", 400);
    const dia = new Date().toISOString().slice(0, 10), clave = "an:" + dia;
    let d;
    try { d = JSON.parse((await kv.get(clave)) || "{}"); } catch (e) { d = {}; }
    d.e = d.e || {}; d.p = d.p || {}; d.o = d.o || {}; d.c = d.c || {};
    d.e[b.e] = (d.e[b.e] || 0) + 1;
    if (b.e === "pagina_vista") {
      if (/^\/[A-Za-z0-9._~\-\/]{0,119}$/.test(b.p || "") && (d.p[b.p] || Object.keys(d.p).length < 300)) d.p[b.p] = (d.p[b.p] || 0) + 1;
      if (C16_ORIGENES.indexOf(b.o) >= 0) d.o[b.o] = (d.o[b.o] || 0) + 1;
      if (/^social-\d{4}-\d{2}-\d{2}$/.test(b.c || "")) d.c[b.c] = (d.c[b.c] || 0) + 1;
    }
    await kv.put(clave, JSON.stringify(d), { expirationTtl: 60 * 60 * 24 * 400 });
    return fin(null, 204);
  }
  if (url.pathname === "/resumen" && req.method === "GET") {
    if (!env.ANALITICA_CLAVE || req.headers.get("Authorization") !== "Bearer " + env.ANALITICA_CLAVE) return fin("no", 403);
    const n = Math.min(31, Math.max(1, parseInt(url.searchParams.get("dias") || "14", 10) || 14));
    const dias = {};
    for (let i = 0; i < n; i++) {
      const dia = new Date(Date.now() - i * 864e5).toISOString().slice(0, 10);
      const raw = await kv.get("an:" + dia);
      if (!raw) continue;
      let d; try { d = JSON.parse(raw); } catch (e) { continue; }
      dias[dia] = { eventos: d.e || {}, paginas: d.p || {}, origenes: d.o || {}, campanas: d.c || {} };
    }
    return new Response(JSON.stringify({ dias }), { status: 200, headers: { ...cors, "content-type": "application/json" } });
  }
  return fin("no", 404);
}
