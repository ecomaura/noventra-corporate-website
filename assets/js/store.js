/* HR Store checkout. Loaded only when STORE_API is set in build.py. */
(function () {
  var API = document.currentScript.getAttribute("data-api");
  var rupees = function (p) { return "₹" + (p / 100).toLocaleString("en-IN"); };
  function post(path, body) {
    return fetch(API + path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error); return j; }); });
  }
  function checkout(id) {
    var d = document.createElement("dialog");
    d.className = "buy";
    d.innerHTML = '<form class="form"><h3>Your details</h3><label>Name<input name="name" required autocomplete="name"></label>' +
      '<label>Email<input type="email" name="email" required autocomplete="email"></label><label>Phone<input type="tel" name="phone" required autocomplete="tel"></label>' +
      '<label class="agree"><input type="checkbox" required> I accept the <a href="terms.html" target="_blank">terms</a> and <a href="refund-policy.html" target="_blank">refund policy</a></label>' +
      '<button class="btn btn-primary">Continue to payment</button><button type="button" class="btn btn-outline">Cancel</button><p class="form-note" role="status"></p></form>';
    document.body.appendChild(d);
    var f = d.querySelector("form"), note = f.querySelector(".form-note"), pay = f.querySelector(".btn-primary");
    f.querySelector(".btn-outline").onclick = function () { d.close(); };
    d.onclose = function () { d.remove(); };
    f.onsubmit = function (e) {
      e.preventDefault();
      pay.disabled = true; note.textContent = "Opening payment…";
      var buyer = { name: f.elements.name.value, email: f.elements.email.value, phone: f.elements.phone.value };
      post("/api/orders", Object.assign({ productId: id }, buyer)).then(function (o) {
        d.close();
        new window.Razorpay({
          key: o.keyId, order_id: o.orderId, amount: o.amount, currency: "INR", name: "Noventra Corporate Services", description: o.title,
          prefill: { name: buyer.name, email: buyer.email, contact: buyer.phone },
          handler: function (res) {
            post("/api/verify", res).then(function (v) { location.href = v.url; }).catch(function () {
              alert("We could not confirm your payment yet. Please email info@noventracorporate.co.in with order ID " + o.orderId + ". Do not pay again.");
            });
          }
        }).open();
      }).catch(function (err) { pay.disabled = false; note.className = "form-note err"; note.textContent = err.message || "Could not start the payment."; });
    };
    d.showModal();
  }
  fetch(API + "/api/products").then(function (r) { return r.json(); }).then(function (data) {
    data.products.forEach(function (p) {
      document.querySelectorAll('[data-product-id="' + p.id + '"]').forEach(function (box) {
        var price = box.querySelector(".price"), btns = box.querySelector(".btns");
        if (!price || !btns) return;
        price.textContent = rupees(p.price); price.hidden = false;
        var req = btns.querySelector('a[href^="mailto:"]'); if (req) req.remove();
        var b = document.createElement("button");
        b.type = "button"; b.className = "btn btn-primary" + (btns.classList.contains("tight") ? " btn-sm" : "");
        b.textContent = "Buy now"; b.onclick = function () { checkout(p.id); };
        btns.appendChild(b);
      });
    });
  }).catch(function () { /* enquiry buttons stay if the store is unreachable */ });
})();
