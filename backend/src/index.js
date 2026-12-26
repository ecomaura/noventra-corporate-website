import ADMIN_HTML from "./admin.html";

const DAY = 86400, LINK_DAYS = 7, MAX_DOWNLOADS = 20, MAX_UPLOAD = 25 * 1024 * 1024;
const now = () => Math.floor(Date.now() / 1000);
const enc = new TextEncoder();
const json = (data, status = 200, headers = {}) => Response.json(data, { status, headers: { "Cache-Control": "no-store", ...headers } });
const fail = (message, status = 400, headers) => json({ error: message }, status, headers);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => "&#" + c.charCodeAt(0) + ";");

async function hmac(secret, message) {
  const key = await crypto.subtle.importKey("raw", enc.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return [...new Uint8Array(await crypto.subtle.sign("HMAC", key, enc.encode(message)))].map((b) => b.toString(16).padStart(2, "0")).join("");
}
function same(a, b) {
  if (typeof a !== "string" || a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}
// Signed, expiring tokens: "<kind>.<subject>.<expiry>.<signature>"
async function sign(env, kind, subject, ttl) {
  const body = `${kind}.${subject}.${now() + ttl}`;
  return `${body}.${await hmac(env.TOKEN_SECRET, body)}`;
}
async function open(env, kind, token) {
  const [k, subject, exp, sig] = String(token || "").split(".");
  if (k !== kind || !same(sig, await hmac(env.TOKEN_SECRET, `${k}.${subject}.${exp}`)) || +exp < now()) return null;
  return subject;
}
const downloadUrl = async (env, origin, orderId) => `${origin}/download?t=${await sign(env, "dl", orderId, LINK_DAYS * DAY)}`;

async function razorpay(env, path, body) {
  const res = await fetch((env.RAZORPAY_API || "https://api.razorpay.com") + "/v1/" + path, {
    method: body ? "POST" : "GET",
    headers: { Authorization: "Basic " + btoa(`${env.RAZORPAY_KEY_ID}:${env.RAZORPAY_KEY_SECRET}`), "Content-Type": "application/json" },
    body: body && JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`Razorpay ${path}: ${res.status}`);
  return res.json();
}

// Marks an order paid only after Razorpay confirms the money is captured for that order.
async function fulfil(env, ctx, origin, orderId, paymentId) {
  const order = await env.DB.prepare("SELECT o.*, p.title FROM orders o JOIN products p ON p.id=o.product_id WHERE o.id=?").bind(orderId).first();
  if (!order || order.status === "revoked") return null;
  if (order.status === "paid") return order;
  let pay = await razorpay(env, "payments/" + encodeURIComponent(paymentId));
  if (pay.order_id !== orderId || pay.amount !== order.amount) return null;
  if (pay.status === "authorized") pay = await razorpay(env, `payments/${pay.id}/capture`, { amount: order.amount, currency: "INR" });
  if (pay.status !== "captured") return null;
  const r = await env.DB.prepare("UPDATE orders SET status='paid', payment_id=?, paid=? WHERE id=? AND status='created'").bind(paymentId, now(), orderId).run();
  if (r.meta.changes && env.RESEND_API_KEY && env.MAIL_FROM) {
    const link = await downloadUrl(env, origin, orderId);
    ctx.waitUntil(fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: "Bearer " + env.RESEND_API_KEY, "Content-Type": "application/json" },
      body: JSON.stringify({ from: env.MAIL_FROM, to: order.email, subject: `Your download: ${order.title}`,
        html: `<p>Thank you for your purchase of ${esc(order.title)}.</p><p><a href="${link}">Download your files</a> (link valid for ${LINK_DAYS} days).</p><p>Order: ${esc(orderId)}</p>` }),
    }));
  }
  return { ...order, status: "paid" };
}

const onSale = "p.on_sale=1 AND p.price>=100 AND EXISTS(SELECT 1 FROM files f WHERE f.product_id=p.id)";

async function publicApi(request, env, ctx, url) {
  const cors = { "Access-Control-Allow-Origin": env.SITE_ORIGIN, "Access-Control-Allow-Headers": "Content-Type", "Access-Control-Allow-Methods": "GET, POST", Vary: "Origin" };
  if (request.method === "OPTIONS") return new Response(null, { headers: cors });

  if (url.pathname === "/api/products") {
    const { results } = await env.DB.prepare(`SELECT p.id, p.price FROM products p WHERE ${onSale}`).all();
    return json({ products: results }, 200, cors);
  }
  if (request.method !== "POST") return fail("Not found", 404, cors);

  if (url.pathname === "/api/webhook") {
    const raw = await request.text();
    if (!env.RAZORPAY_WEBHOOK_SECRET || !same(request.headers.get("X-Razorpay-Signature"), await hmac(env.RAZORPAY_WEBHOOK_SECRET, raw))) return fail("Bad signature", 401);
    const event = JSON.parse(raw);
    const pay = event.payload?.payment?.entity;
    if (["order.paid", "payment.captured"].includes(event.event) && pay?.order_id) await fulfil(env, ctx, url.origin, pay.order_id, pay.id);
    return json({ ok: true });
  }

  if (request.headers.get("Origin") !== env.SITE_ORIGIN) return fail("Not allowed", 403, cors);
  const body = await request.json().catch(() => ({}));

  if (url.pathname === "/api/orders") {
    const [name, email, phone] = ["name", "email", "phone"].map((k) => String(body[k] || "").trim().slice(0, 120));
    if (!name || !/^\S+@\S+\.\S+$/.test(email) || !/^[+\d][\d ()-]{7,}$/.test(phone)) return fail("Enter your name, a valid email and phone number.", 400, cors);
    // The price always comes from the database, never from the browser.
    const p = await env.DB.prepare(`SELECT p.* FROM products p WHERE p.id=? AND ${onSale}`).bind(String(body.productId)).first();
    if (!p) return fail("This product is not available to buy right now.", 404, cors);
    const order = await razorpay(env, "orders", { amount: p.price, currency: "INR", notes: { product_id: p.id } });
    await env.DB.prepare("INSERT INTO orders(id,product_id,amount,name,email,phone,created) VALUES(?,?,?,?,?,?,?)").bind(order.id, p.id, p.price, name, email, phone, now()).run();
    return json({ orderId: order.id, amount: p.price, title: p.title, keyId: env.RAZORPAY_KEY_ID }, 200, cors);
  }

  if (url.pathname === "/api/verify") {
    const { razorpay_order_id: oid, razorpay_payment_id: pid, razorpay_signature: sig } = body;
    if (!same(sig, await hmac(env.RAZORPAY_KEY_SECRET, `${oid}|${pid}`))) return fail("Payment could not be verified.", 400, cors);
    if (!(await fulfil(env, ctx, url.origin, oid, pid))) return fail("Payment is not confirmed yet.", 409, cors);
    return json({ url: await downloadUrl(env, url.origin, oid) }, 200, cors);
  }
  return fail("Not found", 404, cors);
}

const CSS = `*{box-sizing:border-box;margin:0;padding:0}
body{font:16px/1.6 "Plus Jakarta Sans",system-ui,sans-serif;background:#f5f7fb;color:#141d38;min-height:100vh;display:flex;flex-direction:column}
a{color:#0f2a7a;font-weight:700}a:focus-visible{outline:3px solid #f2b705;outline-offset:3px}
header{background:#fff;border-bottom:1px solid #e2e7f1;padding:14px 20px}header img{display:block;height:40px}
main{flex:1;width:100%;max-width:640px;margin:0 auto;padding:32px 16px 48px}
.panel{background:#fff;border:1px solid #e2e7f1;border-radius:12px;box-shadow:0 8px 28px rgba(15,42,122,.08);overflow:hidden}
.top{background:#0a1d58;color:#fff;padding:32px 28px;text-align:center;border-bottom:4px solid #f2b705}
.top h1{font-size:1.65rem;line-height:1.25}.top p{color:#cfd8f3;margin-top:8px}
.badge{width:60px;height:60px;margin:0 auto 16px;border-radius:50%;background:#1faa59;display:grid;place-items:center}
.badge.warn{background:#f2b705;color:#0a1d58;font-size:2rem;font-weight:800}
.body{padding:28px}
.file{border:1px solid #e2e7f1;border-radius:12px;padding:18px;margin-bottom:14px}
.file b{display:block;overflow-wrap:anywhere}.file span{color:#53607e;font-size:.85rem}
.btn{display:flex;align-items:center;justify-content:center;gap:10px;margin-top:14px;padding:16px;border-radius:10px;background:#f2b705;color:#0a1d58;font-size:1.1rem;font-weight:800;text-decoration:none}
.btn:hover{background:#ffc51a}
dl{margin-top:22px;border-top:1px solid #e2e7f1}dl div{display:flex;justify-content:space-between;gap:16px;padding:10px 0;border-bottom:1px solid #e2e7f1;font-size:.92rem}
dt{color:#53607e}dd{font-weight:700;text-align:right;overflow-wrap:anywhere}
.note{margin-top:18px;background:#fffaea;border:1px solid #f3dc8c;border-radius:10px;padding:14px 16px;font-size:.92rem}
.help{text-align:center;margin-top:22px;font-size:.92rem;color:#53607e}`;
const TICK = '<svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12l5 5 9-10"/></svg>';
const ARROW = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 11l5 5 5-5M5 20h14"/></svg>';

function shell(env, { title, intro = "", body = "", ok = false, status = 200 }) {
  const site = esc((env.SITE_URL || env.SITE_ORIGIN).replace(/\/$/, ""));
  return new Response(`<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${esc(title)} | Noventra Corporate Services</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;700;800&display=swap"><style>${CSS}</style></head><body>
<header><a href="${site}/index.html"><img src="${site}/assets/img/logo.svg" alt="Noventra Corporate Services"></a></header>
<main><div class="panel"><div class="top"><div class="badge${ok ? "" : " warn"}">${ok ? TICK : "!"}</div><h1>${esc(title)}</h1>${intro && `<p>${esc(intro)}</p>`}</div>
<div class="body">${body}<p class="help">Need help? <a href="mailto:info@noventracorporate.co.in">Email us</a> or <a href="https://wa.me/917400219180">chat on WhatsApp</a>.<br><a href="${site}/hr-store.html">Back to HR Store</a></p></div></div></main></body></html>`,
    { status, headers: { "Content-Type": "text/html;charset=utf-8", "Cache-Control": "no-store", "Referrer-Policy": "no-referrer" } });
}
const fileSize = (n) => (n < 1048576 ? `${Math.max(1, Math.round(n / 1024))} KB` : `${(n / 1048576).toFixed(1)} MB`);

async function download(env, url) {
  const token = url.searchParams.get("t");
  const orderId = await open(env, "dl", token);
  const order = orderId && (await env.DB.prepare("SELECT o.*, p.title FROM orders o JOIN products p ON p.id=o.product_id WHERE o.id=? AND o.status='paid'").bind(orderId).first());
  if (!order) return shell(env, { title: "This download link is not valid", intro: "It may have expired. Write to us with your order ID and we will send a new one.", status: 403 });
  const { results: files } = await env.DB.prepare("SELECT * FROM files WHERE product_id=? ORDER BY name").bind(order.product_id).all();
  const file = files.find((f) => f.id === url.searchParams.get("f"));
  if (!file) {
    const until = new Date(+token.split(".")[2] * 1000).toLocaleDateString("en-IN", { day: "numeric", month: "long", year: "numeric", timeZone: "Asia/Kolkata" });
    const list = files.map((f) => `<div class="file"><b>${esc(f.name)}</b><span>${fileSize(f.size)}</span><a class="btn" href="/download?t=${esc(token)}&f=${esc(f.id)}">${ARROW} Download${files.length > 1 ? " file" : " your files"}</a></div>`).join("");
    const rows = [["Plan", order.title], ["Amount paid", "₹" + (order.amount / 100).toLocaleString("en-IN")], ["Order ID", order.id], ["Email", order.email]]
      .map(([k, v]) => `<div><dt>${k}</dt><dd>${esc(v)}</dd></div>`).join("");
    return shell(env, {
      ok: true, title: "Payment successful",
      intro: files.length ? `Thank you${order.name ? ", " + order.name : ""}. Your ${order.title} download is ready.` : `Thank you. Your ${order.title} files are not attached yet, so please contact us.`,
      body: `${list}<dl>${rows}</dl>${files.length ? `<p class="note"><b>Save your files now.</b> This link works until ${until}. Keep your order ID for any questions.</p>` : ""}`,
    });
  }
  const object = await env.FILES.get(file.id, "stream");
  if (!object) return shell(env, { title: "File unavailable", intro: "Please contact us and we will send it to you.", status: 404 });
  const r = await env.DB.prepare("UPDATE orders SET downloads=downloads+1 WHERE id=? AND downloads<?").bind(order.id, MAX_DOWNLOADS * files.length).run();
  if (!r.meta.changes) return shell(env, { title: "Download limit reached", intro: "Contact us if you need the files again.", status: 429 });
  return new Response(object, { headers: { "Content-Type": "application/octet-stream", "Content-Disposition": `attachment; filename*=UTF-8''${encodeURIComponent(file.name)}`, "Cache-Control": "no-store" } });
}

async function admin(request, env, url) {
  const path = url.pathname.slice("/admin".length);
  if (path === "" || path === "/") return new Response(ADMIN_HTML, { headers: { "Content-Type": "text/html;charset=utf-8", "X-Frame-Options": "DENY", "Cache-Control": "no-store" } });
  if (request.method !== "GET" && request.headers.get("Origin") !== url.origin) return fail("Not allowed", 403);

  if (path === "/api/login" && request.method === "POST") {
    const ip = request.headers.get("CF-Connecting-IP") || "local";
    const { n } = await env.DB.prepare("SELECT COUNT(*) n FROM logins WHERE ip=? AND at>?").bind(ip, now() - 900).first();
    if (n >= 5) return fail("Too many attempts. Try again in 15 minutes.", 429);
    const { password } = await request.json().catch(() => ({}));
    if (!env.ADMIN_PASSWORD || !same(await hmac(env.TOKEN_SECRET, String(password)), await hmac(env.TOKEN_SECRET, env.ADMIN_PASSWORD))) {
      await env.DB.prepare("INSERT INTO logins VALUES(?,?)").bind(ip, now()).run();
      return fail("Wrong password.", 401);
    }
    const secure = url.protocol === "https:" ? "; Secure" : "";
    return json({ ok: true }, 200, { "Set-Cookie": `s=${await sign(env, "adm", "admin", 8 * 3600)}; HttpOnly; SameSite=Strict; Path=/admin; Max-Age=28800${secure}` });
  }
  const session = /(?:^|; )s=([^;]+)/.exec(request.headers.get("Cookie") || "")?.[1];
  if (!(await open(env, "adm", session))) return fail("Please sign in.", 401);

  if (path === "/api/data") {
    const [p, f, o] = await env.DB.batch([
      env.DB.prepare("SELECT * FROM products ORDER BY id"),
      env.DB.prepare("SELECT * FROM files ORDER BY name"),
      env.DB.prepare("SELECT * FROM orders WHERE status!='created' ORDER BY paid DESC LIMIT 200"),
    ]);
    return json({ products: p.results, files: f.results, orders: o.results });
  }
  if (path === "/api/product" && request.method === "POST") {
    const { id, price, on_sale } = await request.json();
    const paise = price === "" || price == null ? null : Math.round(Number(price) * 100);
    if (paise !== null && !(paise >= 100)) return fail("Price must be at least ₹1.");
    await env.DB.prepare("UPDATE products SET price=?, on_sale=? WHERE id=?").bind(paise, on_sale ? 1 : 0, id).run();
    return json({ ok: true });
  }
  if (path === "/api/file" && request.method === "PUT") {
    const product = url.searchParams.get("product");
    const name = (url.searchParams.get("name") || "").replace(/[\\/\x00-\x1f]/g, "_").slice(0, 150);
    const size = Number(request.headers.get("Content-Length"));
    if (!name || !(size > 0) || size > MAX_UPLOAD) return fail("Choose a file up to 25 MB.");
    if (!(await env.DB.prepare("SELECT 1 FROM products WHERE id=?").bind(product).first())) return fail("Unknown product.", 404);
    const id = crypto.randomUUID();
    await env.FILES.put(id, request.body);
    await env.DB.prepare("INSERT INTO files VALUES(?,?,?,?,?)").bind(id, product, name, size, now()).run();
    return json({ ok: true });
  }
  if (path === "/api/file" && request.method === "DELETE") {
    const id = url.searchParams.get("id");
    await env.DB.prepare("DELETE FROM files WHERE id=?").bind(id).run();
    await env.FILES.delete(id);
    return json({ ok: true });
  }
  if (path === "/api/order" && request.method === "POST") {
    const { id, action } = await request.json();
    if (action === "revoke") {
      await env.DB.prepare("UPDATE orders SET status='revoked' WHERE id=?").bind(id).run();
      return json({ ok: true });
    }
    const r = await env.DB.prepare("UPDATE orders SET downloads=0 WHERE id=? AND status='paid'").bind(id).run();
    return r.meta.changes ? json({ url: await downloadUrl(env, url.origin, id) }) : fail("Order is not paid.");
  }
  return fail("Not found", 404);
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    try {
      if (!env.TOKEN_SECRET || env.TOKEN_SECRET.length < 32) return fail("Server is not configured.", 500);
      if (url.pathname.startsWith("/api/")) return await publicApi(request, env, ctx, url);
      if (url.pathname === "/download") return await download(env, url);
      if (url.pathname === "/admin" || url.pathname.startsWith("/admin/")) return await admin(request, env, url);
      return fail("Not found", 404);
    } catch (e) {
      console.error(e);
      return fail("Something went wrong. Please try again.", 500, { "Access-Control-Allow-Origin": env.SITE_ORIGIN });
    }
  },
};
