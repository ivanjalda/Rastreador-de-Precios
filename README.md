# 📡 Promozia

Rastreador de precios **reales** y ofertas verificadas en **España 🇪🇸 y EE. UU. 🇺🇸**, en español e inglés.
Menús: Moda, Tecnología, Supermercado, Belleza y Viajes.

- El ahorro se mide contra la **media real de los últimos 90 días**, nunca contra el precio tachado.
- Solo se muestran **tiendas verificadas** (5 criterios, cada uno con su prueba).
- Solo precios actualizados en las **últimas 48 horas**.
- Todo automático y gratuito: GitHub Pages + GitHub Actions + Python (solo librería estándar) + Telegram.

Propiedad de Community16 LLC.

## Qué es Promozia (y qué no es) — leer antes de cambiar la web
- Promozia **no vende, no cobra y no envía productos**. Enseña el mejor precio real y lleva a la tienda; la compra, el pago, el envío, las aduanas y las devoluciones los gestiona cada tienda.
- Por eso en la web **no se puede prometer** «pago seguro con Stripe», «aduanas incluidas» ni garantías de importación. Stripe solo se usará para el plan **Premium** cuando el dueño lo autorice.
- Ingresos: enlaces de afiliación (`data/affiliate.json`) y plan Premium (alertas ilimitadas en Telegram).
- Contacto público: info@promozia.com · redes: social@promozia.com.

## Alertas personales en Telegram
- `cloudflare/worker.js`: bot con alta por código personal (`t.me/<bot>?start=<código>`), alertas por palabra, resumen diario (gratis) o al instante (Premium) y el puente del chat de la web con el equipo. Los datos de los usuarios se guardan solo en Cloudflare KV (privado), nunca en este repositorio.
- Pruebas en seco: `node --test tests/worker.test.mjs`.
- Cuando el bot esté desplegado, poner su nombre y la dirección del worker en `data/telegram_bot.json` (`personal_alerts: true`) y la web activa sola el botón.
