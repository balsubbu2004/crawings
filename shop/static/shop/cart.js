let cart = {};
try { cart = JSON.parse(localStorage.getItem("cart")) || {}; } catch (e) {}

function save() {
  try { localStorage.setItem("cart", JSON.stringify(cart)); } catch (e) {}
  const n = Object.values(cart).reduce((a, b) => a + b, 0);
  document.querySelectorAll("[data-count]").forEach(el => el.textContent = n);
}

const data = document.getElementById("catalogue");
const catalogue = data ? JSON.parse(data.textContent) : null;
const total = () => Object.entries(cart).reduce((t, [id, q]) => t + catalogue[id].price * q, 0);

const stepper = (id, q) => `<span class="qty"><button data-step="-1" data-id="${id}" aria-label="One less">−</button><b>${q}</b><button data-step="1" data-id="${id}" aria-label="One more">+</button></span>`;

// Menu pages: show "Add", or "- quantity +" once the item is in the cart
function paint() {
  document.querySelectorAll("[data-item]").forEach(slot => {
    const id = slot.dataset.item;
    slot.innerHTML = cart[id]
      ? stepper(id, cart[id])
      : `<button class="add" data-add="${id}" data-name="${slot.dataset.name}">Add</button>`;
  });
}

function draw() {
  if (!catalogue) return;
  for (const id in cart) if (!catalogue[id]) delete cart[id];  // sold out or removed
  save();
  const ids = Object.keys(cart);
  document.getElementById("empty").hidden = ids.length > 0;
  document.getElementById("filled").hidden = ids.length === 0;
  const lines = document.getElementById("lines");
  lines.replaceChildren(...ids.map(id => {
    const row = document.createElement("div");
    row.className = "card row";
    const text = document.createElement("span");
    text.textContent = `${catalogue[id].label}: ₹${catalogue[id].price * cart[id]}`;
    row.append(text);
    row.insertAdjacentHTML("beforeend", stepper(id, cart[id]));
    return row;
  }));
  document.getElementById("total").textContent = total();
  document.getElementById("delivery").textContent = total() > 500
    ? "Free delivery within 10 km of RNSIT."
    : "Free delivery is for orders above ₹500. Ask us about delivery for this order.";
}

let timer;
document.addEventListener("click", e => {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.add) {
    cart[b.dataset.add] = (cart[b.dataset.add] || 0) + 1;
    save();
    paint();
    const toast = document.getElementById("toast");
    toast.textContent = `Added ${b.dataset.name}`;
    toast.className = "show";
    clearTimeout(timer);
    timer = setTimeout(() => toast.className = "", 1800);
  } else if (b.dataset.step) {
    const id = b.dataset.id;
    cart[id] += Number(b.dataset.step);
    if (cart[id] < 1) delete cart[id];
    save();
    paint();
    draw();
  }
});

const form = document.getElementById("order");
if (form) {
  const now = new Date();
  form.date.min = new Date(now - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  form.addEventListener("submit", e => {
    e.preventDefault();
    const items = Object.entries(cart).map(([id, q]) => `${q} x ${catalogue[id].label} = ₹${catalogue[id].price * q}`);
    const message = ["Hi CraWings, I'd like to order:", ...items, `Total: ₹${total()}`, "",
      `Name: ${form.elements.name.value}`, `Date needed: ${form.date.value}`,
      `Address: ${form.address.value}`, `Notes: ${form.notes.value || "none"}`].join("\n");
    location.href = "https://wa.me/919449524800?text=" + encodeURIComponent(message);
  });
}

window.addEventListener("pageshow", () => {  // also runs after the Back button
  try { cart = JSON.parse(localStorage.getItem("cart")) || {}; } catch (e) {}
  save();
  paint();
  draw();
});
