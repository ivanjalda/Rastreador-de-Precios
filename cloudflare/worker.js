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
 *       · Premium: alertas ilimitadas y en cada vuelta (el plan se marca cuando exista el cobro).
 *  3. POST /contact  → el chat de la web pasa aquí las dudas que no sabe resolver y llegan
 *                       al Telegram del equipo (OWNER_CHAT_ID).
 *
 * Privacidad: los datos (chat de Telegram, alertas, plan) se guardan SOLO en Cloudflare KV
 * (espacio privado PZ_USERS). Nunca en el repositorio público.
 *
 * Configuración en Cloudflare (la hace el dueño o Claude con su permiso):
 *  - Variables secretas: BOT_TOKEN, WEBHOOK_SECRET, OWNER_CHAT_ID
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
    bye: "Tus datos se han borrado. ¡Hasta pronto! Puedes volver cuando quieras desde promozia.com.",
    help: "Escribe /alerta y una palabra (por ejemplo /alerta iPhone). /alertas para verlas, /baja para borrar tus datos.",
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
    bye: "Your data has been deleted. See you soon! You can come back anytime from promozia.com.",
    help: "Type /alert and a word (e.g. /alert iPhone). /alerts to see them, /stop to delete your data.",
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
    const w = norm(arg);
    if (!user.alerts.includes(w)) {
      if (!isPrem && user.alerts.length >= FREE_MAX_ALERTS) return { user, reply: t.limit };
      user.alerts.push(w);
    }
    return { user, reply: t.added(arg, user.alerts.length, isPrem ? 0 : FREE_MAX_ALERTS) };
  }
  if (["/alertas", "/alerts"].includes(cmd)) return { user, reply: t.list(user.alerts) };
  if (["/quitar", "/remove"].includes(cmd)) {
    const w = norm(arg);
    user.alerts = user.alerts.filter((a) => a !== w);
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
export function pickForUser(user, feeds, today) {
  const isPrem = user.plan === "premium";
  if (!user.alerts.length) return { items: [], user };
  if (!isPrem && user.last_digest === today) return { items: [], user };
  const sent = new Set(user.sent || []);
  const pool = []
    .concat((feeds.offers || []).map((o) => ({ id: o.id, region: o.region, text: o.title, extra: o.store, price: o.price, cur: o.currency, url: o.url, kind: "🔥" })))
    .concat((feeds.coupons || []).map((c) => ({ id: c.id, region: c.region, text: c.title, extra: c.store, url: c.url, kind: "🏷️" })))
    .concat((feeds.free || []).map((f) => ({ id: f.id, region: f.region, text: f.title, extra: f.source, url: f.url, kind: "🎁" })));
  const items = pool.filter((x) => x.region === user.region && !sent.has(x.id) && user.alerts.some((a) => norm(x.text + " " + x.extra).includes(a)));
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
    if (request.method === "OPTIONS") return new Response(null, { headers: cors });
    if (url.pathname === "/health") return new Response("ok");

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
