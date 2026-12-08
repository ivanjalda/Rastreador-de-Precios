/* Promozia — extras: favoritos, Mi espacio, planes, panel del dueño y asistente virtual.
   Todo funciona sin servidor. El inicio de sesión con Google se activa al rellenar FIREBASE_CONFIG. */
(function () {
  const FIREBASE_CONFIG = {

  apiKey: "AIzaSyCo5gztw3JlkowfkUAXK2nEumPww5TorNA",

  authDomain: "rastreador-de-precios-92dae.firebaseapp.com",

  projectId: "rastreador-de-precios-92dae",

  storageBucket: "rastreador-de-precios-92dae.firebasestorage.app",

  messagingSenderId: "898967909465",

  appId: "1:898967909465:web:07a2aa2946013148ab6d48"

}; // proyecto Firebase propio y gratuito de Promozia
  const ADMIN_EMAILS = ["community16jalda@gmail.com"];

  const X = {
    es: {
      me: "👤 Mi espacio", fav: "☆ Guardar", faved: "★ Guardado", favs: "⭐ Mis favoritos",
      favEmpty: "Pulsa «☆ Guardar» en cualquier producto y aparecerá aquí, con su precio actualizado.",
      login: "Entrar con Google", logout: "Salir", loginSoon: "El acceso con cuenta llega muy pronto. Mientras tanto, tus favoritos se guardan en este dispositivo.",
      hello: "Hola", plan: "Tu plan", free: "Gratis",
      plansTitle: "💎 Elige tu plan", plansSub: "Empieza gratis. Pásate a Premium cuando quieras más.",
      freeName: "Gratis", freePrice: "0 €", freeList: ["Ofertas de más de 130 tiendas fiables", "Cupones y códigos descuento", "Muestras gratis", "🔔 3 alertas personales en Telegram y un resumen al día", "Favoritos en tu espacio", "Asistente 24 h"],
      premName: "Premium", premPrice: "Próximamente", premList: ["Todo lo del plan Gratis", "🔔 Alertas ilimitadas y al instante en tu Telegram, al precio que tú elijas", "⚡ Errores de precio y chollos flash antes que nadie", "🏷️ Cupones nuevos en cuanto salen", "📈 Historial completo de precios", "🇪🇸🇺🇸 Comparación España vs EE. UU."],
      freeBtn: "Empezar gratis", premBtn: "Avísame cuando abra",
      premNote: "Premium abre muy pronto. Entra gratis con tu cuenta de Google y te avisaremos por correo el primer día, con el precio de lanzamiento.", premIn: "¡Listo! Estás en la lista: te avisaremos al correo de tu cuenta en cuanto abra Premium.",
      admin: "🛠️ Panel del dueño", adminSub: "Cómo va la web, en directo",
      engines: "Motores", stores: "Tiendas", sources: "Conexiones",
      eTracker: "Rastreador de eBay", eEngine: "Motor anti falsas rebajas", eTg: "Avisos de Telegram",
      ok: "funcionando", waiting: "esperando claves", products: "Productos en seguimiento", deals: "Ofertas publicadas", alerts: "Chollos -50%", verified: "Tiendas verificadas",
      lastRun: "Última vuelta", byMenu: "Ofertas por menú", byRegion: "Ofertas por país", skipped: "Filtradas por calidad",
      sk: { store_not_verified: "tienda sin verificar", price_too_old: "precio de más de 48 h", no_valid_offer: "sin oferta válida", bad_menu: "fuera de menú" },
      botTitle: "Zia · tu asistente de Promozia", botHi: "¡Hola! Soy Zia, la asistente de Promozia 👋 Te ayudo a pagar menos: busco el mejor precio real, cupones de una tienda o muestras gratis. Escribe un producto o una tienda (por ejemplo «PS5» o «cupón Nike») o elige abajo.",
      botPh: "Escribe aquí… (ej. «PS5», «Hugo Boss»)", send: "Enviar",
      chips: ["🚀 ¿Cómo empiezo?", "🔥 Mejores chollos", "🏷️ Cupones", "🎁 Muestras gratis", "🔔 Alertas Telegram", "🛡️ ¿Es fiable?", "💎 Premium", "📬 Contacto"],
      aStart: "Es muy fácil:<br>1️⃣ Elige tu país arriba (🇺🇸 EE. UU. o 🇪🇸 España).<br>2️⃣ Busca un producto o entra en un menú (moda, tecnología, súper…). Cada oferta enseña el precio real y la tienda.<br>3️⃣ Pulsa la oferta y compras directamente en la tienda. Guarda con «☆» lo que quieras seguir y entra gratis para tenerlo en «👤 Mi espacio».",
      cpFound: "Cupones y códigos de hoy que coinciden:", frFound: "Cosas gratis de hoy:", aPriv: "Tus datos están a salvo: no vendemos datos y no usamos cookies de publicidad. Lo tienes todo explicado en la <a href=\"/privacidad/\">política de privacidad</a>.", regionSet: "Hecho, ahora te enseño ofertas de",
      found: "Esto es lo que tengo ahora mismo:", notFound: "Ahora mismo no tengo ofertas verificadas de eso. Lo guardo en el radar: en cuanto aparezca un precio real que pase los filtros, saldrá en la web.",
      top: "Los mejores chollos de ahora:", topEmpty: "Estamos reuniendo los primeros precios reales. ¡Vuelve pronto o guarda productos en favoritos!",
      aTrust: "Solo mostramos tiendas que cumplen 5 requisitos: empresa con datos legales, opiniones reales, pago protegido, devoluciones de al menos 14 días y plazos de envío reales. Pulsa «🛡️ Tienda verificada» en cualquier producto para ver las pruebas.",
      aFake: "Guardamos el precio real de cada producto y calculamos su media de los últimos 90 días. El % de ahorro se mide contra esa media, nunca contra el precio tachado de la tienda.",
      aPrem: "Premium abrirá muy pronto: alertas ilimitadas en tu Telegram y avisos en cada vuelta (cada 3 horas), no solo un resumen al día. Pulsa «Avísame» en «Elige tu plan» y te escribimos el día que abra. El plan Gratis ya incluye todas las ofertas, cupones y muestras.",
      aContact: "Escríbenos a <a href=\"mailto:info@promozia.com\">info@promozia.com</a> y te respondemos lo antes posible. También puedes escribir tu duda aquí y pulsar «Enviar a una persona».",
      aCoupon: "Tenemos los cupones y códigos descuento de hoy de tiendas fiables, en el menú «🏷️ Cupones». Si el cupón tiene código, pulsa «Copiar código» y pégalo al pagar en la tienda.",
      aFree: "En «🎁 Gratis» tienes muestras que regalan las marcas (con el enlace para pedirlas) y webs donde la gente regala cosas de segunda mano.",
      aTg: "Con Telegram recibes en privado las alertas de lo que tú busques: las estamos terminando de activar: pulsa «👤 Entra gratis y guarda tus ofertas» en el inicio y te avisamos por correo el día que se abran. Gratis: 3 alertas y un resumen al día; Premium: ilimitadas y al instante.",
      aBuy: "Promozia no vende ni envía productos: te llevamos a la oferta y compras directamente en la tienda, con su pago, envío y devolución. Para un pedido, escribe a la tienda donde compraste.",
      human: "Enviar a una persona", sentOk: "¡Enviado! Te respondemos lo antes posible.", unknown: "No tengo esa respuesta todavía. Puedes enviar tu pregunta a una persona del equipo:",
      aHelp: "Puedo buscar productos (escribe una marca o un producto), enseñarte los mejores chollos o explicarte cómo verificamos tiendas y precios."
    },
    en: {
      me: "👤 My space", fav: "☆ Save", faved: "★ Saved", favs: "⭐ My favorites",
      favEmpty: "Tap «☆ Save» on any product and it will show up here with its updated price.",
      login: "Sign in with Google", logout: "Sign out", loginSoon: "Account sign-in is coming very soon. Meanwhile your favorites are saved on this device.",
      hello: "Hi", plan: "Your plan", free: "Free",
      plansTitle: "💎 Choose your plan", plansSub: "Start free. Upgrade to Premium whenever you want more.",
      freeName: "Free", freePrice: "$0", freeList: ["Deals from 130+ trusted stores", "Coupons and promo codes", "Free samples", "🔔 3 personal Telegram alerts and a daily digest", "Favorites in your space", "24/7 assistant"],
      premName: "Premium", premPrice: "Coming soon", premList: ["Everything in Free", "🔔 Unlimited instant alerts in your Telegram, at the price you choose", "⚡ Price errors and flash deals first", "🏷️ New coupons as soon as they drop", "📈 Full price history", "🇪🇸🇺🇸 Spain vs USA comparison"],
      freeBtn: "Start free", premBtn: "Notify me when it opens",
      premNote: "Premium opens very soon. Sign in free with your Google account and we'll email you on day one, with the launch price.", premIn: "You're on the list! We'll email the address on your account as soon as Premium opens.",
      admin: "🛠️ Owner panel", adminSub: "How the site is doing, live",
      engines: "Engines", stores: "Stores", sources: "Connections",
      eTracker: "eBay tracker", eEngine: "Fake-sale engine", eTg: "Telegram alerts",
      ok: "running", waiting: "waiting for keys", products: "Products tracked", deals: "Deals published", alerts: "-50% deals", verified: "Verified stores",
      lastRun: "Last run", byMenu: "Deals by menu", byRegion: "Deals by country", skipped: "Filtered for quality",
      sk: { store_not_verified: "store not verified", price_too_old: "price older than 48 h", no_valid_offer: "no valid offer", bad_menu: "outside menus" },
      botTitle: "Zia · your Promozia assistant", botHi: "Hi! I'm Zia, Promozia's assistant 👋 I help you pay less: I find the best real price, a store's coupons or free samples. Type a product or a store (e.g. «PS5» or «Nike coupon») or pick below.",
      botPh: "Type here… (e.g. «PS5», «Hugo Boss»)", send: "Send",
      chips: ["🚀 How do I start?", "🔥 Top deals", "🏷️ Coupons", "🎁 Free samples", "🔔 Telegram alerts", "🛡️ Is it reliable?", "💎 Premium", "📬 Contact"],
      aStart: "It's easy:<br>1️⃣ Pick your country at the top (🇺🇸 USA or 🇪🇸 Spain).<br>2️⃣ Search a product or open a menu (fashion, tech, grocery…). Every deal shows the real price and the store.<br>3️⃣ Tap the deal and buy directly from the store. Save what you want to follow with «☆» and join free to keep it in «👤 My space».",
      cpFound: "Today's matching coupons and codes:", frFound: "Today's freebies:", aPriv: "Your data is safe: we don't sell data and we don't use advertising cookies. Everything is explained in our <a href=\"/privacy/\">privacy policy</a>.", regionSet: "Done, now showing deals from",
      found: "Here's what I have right now:", notFound: "I have no verified deals for that right now. It's on the radar: as soon as a real price passes our filters, it will show up on the site.",
      top: "Today's top deals:", topEmpty: "We're gathering the first real prices. Come back soon or save products to favorites!",
      aTrust: "We only show stores that meet 5 requirements: legal company details, real reviews, protected payment, returns within at least 14 days and real shipping times. Tap «🛡️ Verified store» on any product to see the proof.",
      aFake: "We record each product's real price and calculate its 90-day average. Savings are measured against that average, never against the store's crossed-out price.",
      aPrem: "Premium opens very soon: unlimited alerts in your Telegram and updates every round (every 3 hours), not just a daily digest. Tap «Notify me» in «Choose your plan» and we'll email you the day it opens. The Free plan already includes every deal, coupon and sample.",
      aContact: "Email us at <a href=\"mailto:info@promozia.com\">info@promozia.com</a> and we will get back to you soon. You can also type your question here and tap «Send to a person».",
      aCoupon: "Today's coupons and promo codes from trusted stores are in the «🏷️ Coupons» menu. If a coupon has a code, tap «Copy code» and paste it at checkout in the store.",
      aFree: "In «🎁 Free» you'll find samples brands give away (with the link to request them) and sites where people give away second-hand items.",
      aTg: "With Telegram you get private alerts for whatever you're looking for: we're finishing them now: tap «👤 Join free and save your deals» on the home page and we'll email you the day they open. Free: 3 alerts and a daily digest; Premium: unlimited and instant.",
      aBuy: "Promozia doesn't sell or ship products: we take you to the deal and you buy directly from the store, with its payment, shipping and returns. For an order, contact the store where you bought.",
      human: "Send to a person", sentOk: "Sent! We'll get back to you soon.", unknown: "I don't have that answer yet. You can send your question to a person on our team:",
      aHelp: "I can search products (type a brand or product), show today's top deals or explain how we verify stores and prices."
    }
  };
  const tx = () => X[S.lang];

  /* ---------- estilos ---------- */
  const css = `
  .favbtn{font-size:12px;padding:3px 9px;border-radius:6px;border:1px solid var(--line);color:var(--muted);margin-left:6px}
  .favbtn.on{border-color:var(--gold);color:var(--gold)}
  .mebtn{padding:6px 12px;border:1px solid var(--acc);border-radius:8px;font-size:13px;color:var(--acc);white-space:nowrap}
  .plans{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin:10px 0 6px}
  .plan{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:22px;display:flex;flex-direction:column;gap:10px}
  .plan.pro{border-color:var(--gold);background:linear-gradient(160deg,rgba(245,197,66,.08),var(--card) 55%)}
  .plan h3{font-size:20px}.plan .pp{font-size:28px;font-weight:800}
  .plan ul{list-style:none;display:grid;gap:6px;font-size:14px;color:var(--muted)}
  .plan ul li:before{content:"✓ ";color:var(--acc);font-weight:800}
  .plan button{margin-top:auto;padding:12px;border-radius:10px;font-weight:800;background:var(--acc);color:#06130f}
  .plan.pro button{background:var(--gold)}
  .kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:10px 0}
  .kpi{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px}
  .kpi b{display:block;font-size:26px;color:var(--acc)}.kpi span{font-size:12px;color:var(--muted)}
  .dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;background:var(--acc)}
  .dot.w{background:var(--gold)}
  .row{display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px dashed var(--line);font-size:14px}
  .bot-fab{position:fixed;right:18px;bottom:18px;z-index:60;width:58px;height:58px;border-radius:50%;background:var(--acc);color:#06130f;font-size:26px;box-shadow:0 8px 24px rgba(0,0,0,.45)}
  .bot{position:fixed;right:18px;bottom:88px;z-index:60;width:min(380px,calc(100vw - 24px));height:min(540px,calc(100vh - 120px));background:var(--bg2);border:1px solid var(--line);border-radius:16px;display:none;flex-direction:column;overflow:hidden;box-shadow:0 12px 40px rgba(0,0,0,.55)}
  .bot.on{display:flex}
  .bot header{position:static;display:flex;justify-content:space-between;align-items:center;padding:12px 14px;background:var(--card);border-bottom:1px solid var(--line);font-weight:800}
  .bot .msgs{flex:1;overflow:auto;padding:12px;display:flex;flex-direction:column;gap:8px}
  .bot .m{max-width:88%;padding:9px 12px;border-radius:12px;font-size:14px;line-height:1.4}
  .bot .m.b{background:var(--card);align-self:flex-start}
  .bot .m.u{background:var(--acc);color:#06130f;align-self:flex-end}
  .bot .m a{color:var(--acc);text-decoration:underline}
  .bot .chips{display:flex;flex-wrap:wrap;gap:6px;padding:0 12px 8px}
  .bot .chips button{font-size:12px;padding:5px 9px;border:1px solid var(--line);border-radius:999px;color:var(--muted)}
  .bot form{display:flex;gap:6px;padding:10px;border-top:1px solid var(--line)}
  .bot input{flex:1;background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:10px;color:var(--txt)}
  .bot form button{background:var(--acc);color:#06130f;font-weight:800;border-radius:10px;padding:0 14px}
  @media(max-width:900px){.plans,.kpis{grid-template-columns:1fr 1fr}}
  @media(max-width:560px){.plans{grid-template-columns:1fr}}`;
  const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  let USER = null;
  /* ---------- favoritos: cada perfil tiene los suyos ---------- */
  const fkey = () => "rdp_favs_" + (USER ? USER.uid : "anon");
  const getFavs = () => { try { return JSON.parse(localStorage.getItem(fkey()) || "[]"); } catch (e) { return []; } };
  const setFavs = (a) => { try { localStorage.setItem(fkey(), JSON.stringify(a)); } catch (e) {} };
  window.toggleFav = function (id) {
    const f = getFavs(); const i = f.indexOf(id);
    if (i >= 0) f.splice(i, 1); else f.push(id);
    setFavs(f); render();
  };

  /* ---------- cuenta ---------- */
  window.doLogin = function () {
    if (!FIREBASE_CONFIG || !window.firebase) { alertBox(tx().loginSoon); return; }
    firebase.auth().signInWithPopup(new firebase.auth.GoogleAuthProvider());
  };
  window.doLogout = function () { if (window.firebase && FIREBASE_CONFIG) firebase.auth().signOut(); };
  function alertBox(msg) { openModal(`<h3>👤</h3><p>${msg}</p>`); }
  if (FIREBASE_CONFIG) {
    const load = (src) => new Promise((ok) => { const s = document.createElement("script"); s.src = src; s.onload = ok; document.head.appendChild(s); });
    load("https://www.gstatic.com/firebasejs/10.12.2/firebase-app-compat.js")
      .then(() => load("https://www.gstatic.com/firebasejs/10.12.2/firebase-auth-compat.js"))
      .then(() => { firebase.initializeApp(FIREBASE_CONFIG); firebase.auth().onAuthStateChanged((u) => { USER = u; render(); }); });
  }
  const isAdmin = () => USER && ADMIN_EMAILS.includes((USER.email || "").toLowerCase());
  let HEALTH = null, GROWTH = null;
  Promise.all([getJSON("data/health.json", null), getJSON("data/growth.json", null)]).then(([h, g]) => { HEALTH = h; GROWTH = g; render(); });
  function careHTML() {
    const es = S.lang === "es", h = HEALTH || {}, g = GROWTH || {}, td = g.today || {};
    const li = (a) => (a && a.length ? a.map((x) => `<div class="row"><span>${esc(x)}</span></div>`).join("") : `<div class="row"><span class="meta">${es ? "Nada pendiente" : "Nothing pending"}</span></div>`);
    return `<div class="grid3">
      <div class="box"><h3>🩺 ${es ? "Mantenimiento automático" : "Auto maintenance"}</h3>
        <div class="row"><span>${es ? "Estado" : "Status"}</span><b>${h.date ? (h.ok ? (es ? "✅ Todo bien" : "✅ All good") : (es ? "⚠️ Revisando" : "⚠️ Checking")) : "—"}</b></div>
        ${(h.checks || []).map((c) => `<div class="row"><span><i class="dot ${c.ok ? "" : "w"}"></i>${esc(c.name)}</span><b>${c.ok ? "OK" : "⚠️"}</b></div>`).join("")}
        <div class="row"><span>${es ? "Última revisión" : "Last check"}</span><b>${h.date ? new Date(h.date).toLocaleString(es ? "es-ES" : "en-US") : "—"}</b></div></div>
      <div class="box"><h3>🔧 ${es ? "Arreglos y avisos" : "Fixes and alerts"}</h3>${li([...(h.fixes || []).map((x) => "✅ " + x), ...(h.warnings || []).map((x) => "⚠️ " + x)])}</div>
      <div class="box"><h3>📈 ${es ? "Mejora diaria" : "Daily growth"}</h3>
        <div class="row"><span>${es ? "Búsquedas en el radar" : "Searches on radar"}</span><b>${td.watchlist_size ?? "—"}</b></div>
        <div class="row"><span>${es ? "Añadidas hoy" : "Added today"}</span><b>${(td.added_queries || []).length}</b></div>
        ${(td.added_queries || []).map((x) => `<div class="row"><span class="meta">+ ${esc(x)}</span></div>`).join("")}
        <h3 style="margin-top:12px">${es ? "Próximos pasos" : "Next steps"}</h3>${li(g.next_steps)}</div>
    </div>`;
  }

  /* ---------- tarjetas con botón de favorito ---------- */
  const baseCard = window.cardHTML;
  window.cardHTML = function (d) {
    const on = getFavs().includes(d.id);
    const btn = `<button class="favbtn ${on ? "on" : ""}" onclick="toggleFav('${esc(d.id)}')">${on ? tx().faved : tx().fav}</button>`;
    return baseCard(d).replace(`${T().verified}</button></span>`, `${T().verified}</button>${btn}</span>`);
  };

  window.premNotify = function () { const t = tx(); try { localStorage.setItem("pz_premium_interest", "1"); } catch (e) {} openModal(USER ? `<h3>⭐ Premium</h3><p>${t.premIn}</p>` : `<h3>⭐ Premium</h3><p>${t.premNote}</p><button class="go" style="margin-top:14px;width:100%" onclick="closeModal();doLogin()">${t.login}</button>`); };

  /* ---------- planes ---------- */
  function plansHTML() {
    const t = tx();
    return `<h2>${t.plansTitle} <small>${t.plansSub}</small></h2>
    <div class="plans" id="planes">
      <div class="plan"><h3>${t.freeName}</h3><div class="pp">${t.freePrice}</div><ul>${t.freeList.map((x) => `<li>${x}</li>`).join("")}</ul>
        <button onclick="go('me')">${t.freeBtn}</button></div>
      <div class="plan pro"><h3>⭐ ${t.premName}</h3><div class="pp">${t.premPrice}</div><ul>${t.premList.map((x) => `<li>${x}</li>`).join("")}</ul>
        <button onclick="premNotify()">${t.premBtn}</button></div>
    </div>`;
  }

  /* ---------- panel del dueño ---------- */
  function adminHTML() {
    const t = tx(), s = ST || {}, hasEbay = (s.products_in || 0) > 0;
    const kv = (o, lab) => Object.entries(o || {}).map(([k, v]) => `<div class="row"><span>${lab ? lab(k) : esc(k)}</span><b>${v}</b></div>`).join("");
    return `<h2 style="margin-top:22px">${t.admin} <small>${t.adminSub}</small></h2>
    <div class="kpis">
      <div class="kpi"><b>${s.products_in ?? 0}</b><span>${t.products}</span></div>
      <div class="kpi"><b>${s.deals_out ?? 0}</b><span>${t.deals}</span></div>
      <div class="kpi"><b>${s.alerts_out ?? 0}</b><span>${t.alerts}</span></div>
      <div class="kpi"><b>${s.stores_verified ?? 0}/${s.stores_total ?? 0}</b><span>${t.verified}</span></div>
    </div>
    <div class="grid3">
      <div class="box"><h3>${t.engines}</h3>
        <div class="row"><span><i class="dot ${hasEbay ? "" : "w"}"></i>${t.eTracker}</span><b>${hasEbay ? t.ok : t.waiting}</b></div>
        <div class="row"><span><i class="dot ${s.ok === false ? "w" : ""}"></i>${t.eEngine}</span><b>${s.ok === false ? "⚠️" : t.ok}</b></div>
        <div class="row"><span><i class="dot w"></i>${t.eTg}</span><b>${t.waiting}</b></div>
        <div class="row"><span>${t.lastRun}</span><b>${s.last_run ? new Date(s.last_run).toLocaleString(S.lang === "es" ? "es-ES" : "en-US") : "—"}</b></div>
      </div>
      <div class="box"><h3>${t.byMenu}</h3>${kv(s.deals_by_menu, (k) => T().menus[k] || k)}<h3 style="margin-top:12px">${t.byRegion}</h3>${kv(s.deals_by_region, (k) => T().region[k] || k)}</div>
      <div class="box"><h3>${t.skipped}</h3>${kv(s.skipped, (k) => t.sk[k] || k)}<h3 style="margin-top:12px">${t.sources}</h3>${SRC.map((x) => `<div class="row"><span>${esc(x.name)}</span><b style="color:var(--muted);font-weight:400">${esc(x.status)}</b></div>`).join("")}</div>
    </div>`;
  }

  /* ---------- Mi espacio ---------- */
  function meHTML() {
    const t = tx(), favs = getFavs();
    const items = D.deals.filter((d) => favs.includes(d.id));
    const head = USER
      ? `<div class="box" style="display:flex;justify-content:space-between;align-items:center"><div><b>${t.hello}, ${esc(USER.displayName || USER.email)}</b><br><span class="meta">${t.plan}: ${t.free}</span></div><button class="mebtn" onclick="doLogout()">${t.logout}</button></div>`
      : `<div class="box" style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap"><span class="meta">${FIREBASE_CONFIG ? "" : t.loginSoon}</span><button class="mebtn" onclick="doLogin()">${t.login}</button></div>`;
    return `<h2 style="margin-top:22px">${t.me}</h2>${head}
      ${isAdmin() ? adminHTML() + (window.enginesHTML ? enginesHTML() : "") + careHTML() : ""}
      <h2>${t.favs}</h2>
      ${items.length ? `<div class="cards">${items.map(cardHTML).join("")}</div>` : `<div class="empty">${t.favEmpty}</div>`}
      ${plansHTML()}`;
  }

  /* ---------- enganchar a la web ---------- */
  const baseHome = window.homeHTML;
  window.homeHTML = function () {
    const h = baseHome();
    const cut = h.lastIndexOf("<h2>");
    return h.slice(0, cut) + plansHTML() + h.slice(cut);
  };
  const baseRender = window.render;
  window.render = function () {
    if (S.menu === "me") {
      const m = S.menu; S.menu = "inicio"; baseRender(); S.menu = m;
      $("#nav").querySelectorAll("button").forEach((b) => b.classList.remove("on"));
      $("#app").innerHTML = meHTML();
    } else baseRender();
    const tg = $("#toggles");
    if (tg && !tg.querySelector(".mebtn")) tg.insertAdjacentHTML("beforeend", `<button class="mebtn ${S.menu === "me" ? "on" : ""}" onclick="go('me')">${tx().me}</button>`);
    botLang();
  };
  if (location.hash.slice(1) === "me") S.menu = "me";

  /* ---------- asistente virtual ---------- */
  document.body.insertAdjacentHTML("beforeend", `
    <button class="bot-fab" id="botFab" aria-label="Asistente">💬</button>
    <div class="bot" id="bot"><header><span id="botT"></span><button onclick="document.getElementById('bot').classList.remove('on')">×</button></header>
      <div class="msgs" id="botM"></div><div class="chips" id="botC"></div>
      <form id="botF"><input id="botI" autocomplete="off"><button id="botS"></button></form></div>`);
  const M = $("#botM");
  function say(html, who) { M.insertAdjacentHTML("beforeend", `<div class="m ${who || "b"}">${html}</div>`); M.scrollTop = M.scrollHeight; }
  function list(ds) {
    return ds.slice(0, 5).map((d) => `• <a href="${esc(safeUrl(d.best.url))}" target="_blank" rel="nofollow sponsored noopener">${esc(d.name)}</a> — <b>${money(d.best.price, d.best.currency)}</b> ${d.saving_pct ? `(-${Math.round(d.saving_pct)}%)` : ""} · ${esc(d.best.store_name)}`).join("<br>");
  }
  function offList(os) { return os.slice(0, 5).map((o) => `• <a href="${esc(safeUrl(o.url))}" target="_blank" rel="nofollow noopener">${esc(o.title)}</a> — <b>${o.price != null ? money(o.price, o.currency) : ""}</b> · ${esc(o.store)}`).join("<br>"); }
function answer(q) {
    const t = tx(), s = q.toLowerCase();
    const has = (...w) => w.some((x) => s.includes(x));
    if (has("empiez", "empez", "funciona", "start", "how does", "how do", "cómo uso", "como uso")) return t.aStart;
    if (has("privacid", "privacy", "mis datos", "my data", "cookie")) return t.aPriv;
    const toUS = /\b(usa|eeuu|ee\. ?uu\.?|estados unidos|united states|us)\b/.test(s), toES = /\b(españa|espana|spain)\b/.test(s);
    if ((toUS || toES) && !(toUS && toES) && s.split(/\s+/).length <= 4) { S.region = toUS ? "us" : "es"; try { render(); } catch (e) {} return t.regionSet + " " + (toUS ? "🇺🇸" : "🇪🇸") + "."; }
    const stripW = (w) => s.replace(new RegExp("\\b(" + w + ")\\b", "g"), " ").split(/\s+/).filter((x) => x.length > 1);
    if (has("cupon", "cupón", "coupon", "codigo", "código", "code", "promo")) {
      const ws = stripW("cupones|cupón|cupon|coupons|coupon|codigos|códigos|codigo|código|code|codes|promo|de|para|for|en|at|hay|any");
      const cs = (typeof CPN !== "undefined" ? CPN : []).filter((c) => c.region === S.region && ws.length && ws.every((w) => (c.store + " " + c.title).toLowerCase().includes(w)));
      if (cs.length) return t.cpFound + "<br>" + cs.slice(0, 5).map((c) => `• <a href="${esc(safeUrl(c.url))}" target="_blank" rel="nofollow noopener">${esc(c.title)}</a>${c.code ? ` · <b>${esc(c.code)}</b>` : ""} · ${esc(c.store)}`).join("<br>");
      return t.aCoupon;
    }
    if (has("gratis", "muestra", "free", "sample", "regal")) {
      const fs = (typeof FREE !== "undefined" ? FREE : []).filter((f) => f.region === S.region);
      if (fs.length) return t.aFree + "<br><br>" + t.frFound + "<br>" + fs.slice(0, 4).map((f) => `• <a href="${esc(safeUrl(f.url))}" target="_blank" rel="nofollow noopener">${esc(f.title)}</a>`).join("<br>");
      return t.aFree;
    }
    if (has("chollo", "mejor", "top", "best", "deal")) { const ds = D.deals.filter((d) => d.region === S.region); if (ds.length) return t.top + "<br>" + list(ds); const os = (typeof OFF !== "undefined" ? OFF : []).filter((o) => o.region === S.region).sort((a, b) => (b.temp || 0) - (a.temp || 0)); return os.length ? t.top + "<br>" + offList(os) : t.topEmpty; }
    if (has("fiab", "estafa", "seguro", "verific", "reliab", "scam", "safe", "trust")) return t.aTrust;
    if (has("falsa", "rebaja", "media", "fake", "average", "sale")) return t.aFake;
    if (has("cupon", "cupón", "coupon", "codigo", "código", "code", "promo")) return t.aCoupon;
    if (has("gratis", "muestra", "free", "sample", "regal")) return t.aFree;
    if (has("telegram", "alerta", "alert", "aviso")) return t.aTg;
    if (has("pedido", "order", "envío", "envio", "shipping", "devol", "return", "reembolso", "refund", "comprar", "buy")) return t.aBuy;
    if (has("premium", "suscrip", "plan", "pagar", "precio del", "subscri", "price of")) return t.aPrem;
    if (has("contact", "correo", "email", "mail")) return t.aContact;
    if (has("hola", "ayuda", "help", "hello", "hi ")) return t.aHelp;
    const words = s.split(/\s+/).filter((w) => w.length > 1);
    const ds = D.deals.filter((d) => words.every((w) => (d.name + " " + d.brand).toLowerCase().includes(w)));
    if (ds.length) return t.found + "<br>" + list(ds); const os = (typeof OFF !== "undefined" ? OFF : []).filter((o) => o.region === S.region && words.every((w) => (o.title + " " + o.store).toLowerCase().includes(w))); if (os.length) return t.found + "<br>" + offList(os);
    LASTQ = q; return (words.length > 3 ? t.unknown : t.notFound + "<br>" + t.unknown) + `<br><button class="mebtn" style="margin-top:6px" onclick="sendHuman()">${t.human}</button>`;
  }
  let LASTQ = "";
  /* Lo que el asistente no sabe se pasa a una persona: al Telegram del equipo (si el bot está activo) o por correo */
  window.sendHuman = function () {
    const t = tx(), tg = (typeof TG !== "undefined" && TG) || {};
    if (tg.worker_url) {
      fetch(tg.worker_url.replace(/\/$/, "") + "/contact", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ msg: LASTQ, lang: S.lang, region: S.region, page: location.href }) })
        .then((r) => say(r.ok ? t.sentOk : t.aContact)).catch(() => say(t.aContact));
    } else {
      location.href = "mailto:info@promozia.com?subject=" + encodeURIComponent("Promozia") + "&body=" + encodeURIComponent(LASTQ);
      say(t.aContact);
    }
  };
  function ask(q) {
    if (!q.trim()) return; say(esc(q), "u");
    const r = answer(q), tg = (typeof TG !== "undefined" && TG) || {};
    // Si Zia no lo sabe y la IA de respaldo está encendida, pregunta a la IA (solo datos de Promozia)
    if (LASTQ === q && tg.worker_url && tg.ai) {
      fetch(tg.worker_url.replace(/\/$/, "") + "/ia", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ q, lang: S.lang }) })
        .then((x) => x.json()).then((j) => say(j.ok ? esc(j.text) + `<br><button class="mebtn" style="margin-top:6px" onclick="sendHuman()">${tx().human}</button>` : r))
        .catch(() => say(r));
      return;
    }
    setTimeout(() => say(r), 250);
  }
  function botLang() {
    const t = tx();
    $("#botT").textContent = "🤖 " + t.botTitle; $("#botI").placeholder = t.botPh; $("#botS").textContent = t.send;
    $("#botC").innerHTML = t.chips.map((c) => `<button type="button">${c}</button>`).join("");
    $("#botC").querySelectorAll("button").forEach((b) => (b.onclick = () => ask(b.textContent)));
  }
  $("#botFab").onclick = () => { const b = $("#bot"); b.classList.toggle("on"); if (!M.children.length) say(tx().botHi); };
  $("#botF").onsubmit = (e) => { e.preventDefault(); const i = $("#botI"); ask(i.value); i.value = ""; };

  render();
})();
