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

const shell = (title, body, status = 200) => new Response(
  `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${esc(title)}</title><style>body{font:16px/1.6 system-ui,sans-serif;color:#141d38;max-width:34rem;margin:3rem auto;padding:0 1.2rem}h1{color:#0f2a7a;font-size:1.5rem}li{margin:.6rem 0}a{color:#0f2a7a;font-weight:700}</style><h1>${esc(title)}</h1>${body}<p>Need help? Email info@noventracorporate.co.in.</p>`,
  { status, headers: { "Content-Type": "text/html;charset=utf-8", "Cache-Control": "no-store", "Referrer-Policy": "no-referrer" } });

async function download(env, url) {
  const token = url.searchParams.get("t");
  const orderId = await open(env, "dl", token);
  const order = orderId && (await env.DB.prepare("SELECT o.*, p.title FROM orders o JOIN products p ON p.id=o.product_id WHERE o.id=? AND o.status='paid'").bind(orderId).first());
  if (!order) return shell("This download link is not valid", "<p>It may have expired. Write to us with your order ID and we will send a new one.</p>", 403);
  const { results: files } = await env.DB.prepare("SELECT * FROM files WHERE product_id=? ORDER BY name").bind(order.product_id).all();
  const file = files.find((f) => f.id === url.searchParams.get("f"));
  if (!file) return shell(order.title, `<p>Order ${esc(order.id)}. This link works for ${LINK_DAYS} days, so save your files now.</p><ul>${files.map((f) => `<li><a href="/download?t=${esc(token)}&f=${f.id}">${esc(f.name)}</a></li>`).join("")}</ul>`);
  const object = await env.FILES.get(file.id, "stream");
  if (!object) return shell("File unavailable", "<p>Please contact us and we will send it to you.</p>", 404);
  const r = await env.DB.prepare("UPDATE orders SET downloads=downloads+1 WHERE id=? AND downloads<?").bind(order.id, MAX_DOWNLOADS * files.length).run();
  if (!r.meta.changes) return shell("Download limit reached", "<p>Contact us if you need the files again.</p>", 429);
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
