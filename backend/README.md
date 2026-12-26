# HR Store backend

Cloudflare Worker: Razorpay checkout, private kit storage (R2), orders (D1) and the admin panel at `/admin`.

## Go live
1. Create a Cloudflare account (R2 needs a payment method on file, even within the free tier) and a Razorpay account (KYC needed for live keys).
2. In `backend/`:
   ```
   npx wrangler login
   npx wrangler d1 create noventra-store      # copy database_id into wrangler.toml
   npx wrangler r2 bucket create noventra-kits
   npx wrangler d1 migrations apply noventra-store --remote
   npx wrangler secret put ADMIN_PASSWORD     # long and unique
   npx wrangler secret put TOKEN_SECRET       # output of: openssl rand -hex 32
   npx wrangler secret put RAZORPAY_KEY_ID    # start with rzp_test_ keys
   npx wrangler secret put RAZORPAY_KEY_SECRET
   npx wrangler secret put RAZORPAY_WEBHOOK_SECRET
   npx wrangler deploy
   ```
3. Razorpay dashboard, Webhooks: add `<worker URL>/api/webhook`, events `order.paid` and `payment.captured`, same webhook secret.
4. Open `<worker URL>/admin`, upload files, set prices, tick "On sale".
5. Set `STORE_API` in `build.py` to the worker URL (no trailing slash), run `python3 build.py`, commit and push.
6. Make a test payment, then replace the test keys with live keys.

## Optional: email the download link
Set secrets `RESEND_API_KEY` and `MAIL_FROM` (a sender on a domain verified in Resend). Without them the buyer gets the link on screen only, and you can issue a new one from the admin panel.

## Limits
Uploads up to 50 MB per file. Links last 7 days. Adding a new product still means editing `PRODUCTS` in `build.py` and inserting a row in the `products` table.
