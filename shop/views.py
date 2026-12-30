import json
import re
from django.contrib.staticfiles import finders
from django.http import Http404
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.text import slugify
from .forms import OrderForm
from .models import Item, Order, PaymentSettings

SIZE = re.compile(r"^([\d.]+ ?k?g) cakes$", re.I)   # "500 g cakes", "1 kg cakes"
ICONS = {"cakes": "🎂", "bento-cakes": "🍰", "jar-cakes": "🫙", "muffins": "🧁",
         "cupcakes": "🧁", "cookies": "🍪", "brownies": "🍫", "parfaits": "🍨"}

def available():
    return Item.objects.filter(available=True).select_related("category").order_by(
        "category__order", "order", "id")

def groups():
    """Menu types. All the size categories are merged into one "Cakes" type."""
    found = {}
    for item in available():
        size = SIZE.match(item.category.name)
        name = "Cakes" if size else item.category.name
        slug = slugify(name)
        g = found.setdefault(slug, {"slug": slug, "name": name, "icon": ICONS.get(slug, "🍽️"),
            "note": "" if size else item.category.note, "items": [], "sizes": [], "flavours": {}})
        g["items"].append(item)
        if size:
            label = size.group(1)
            if label not in g["sizes"]:
                g["sizes"].append(label)
            g["flavours"].setdefault(item.name, {})[label] = item
    for g in found.values():
        g["low"] = min(i.price for i in g["items"])
        g["rows"] = [(f, [(s, by.get(s)) for s in g["sizes"]]) for f, by in g["flavours"].items()]
    return found

def photo(slug):
    for ext in ("jpg", "jpeg", "png", "webp"):
        path = f"shop/types/{slug}.{ext}"
        if finders.find(path):
            return path
    return ""

def menu(request):
    found = groups()
    for slug, g in found.items():
        g["photo"] = photo(slug)
    return render(request, "menu.html", {"groups": found.values()})

def category(request, slug):
    group = groups().get(slug)
    if not group:
        raise Http404("Nothing available here")
    return render(request, "category.html", {"group": group})

def catalogue():
    out = {}
    for i in available():
        size = SIZE.match(i.category.name)
        label = f"{i.name} cake, {size.group(1)}" if size else f"{i.name} ({i.category.name})"
        out[str(i.id)] = {"label": label, "price": i.price}
    return out

def cart(request):
    items, error = catalogue(), ""
    form = OrderForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:  # prices always come from the database, never from the browser
            picked = json.loads(request.POST.get("items", ""))
            lines = [(items[k], int(q)) for k, q in picked.items() if 0 < int(q) <= 50]
        except (ValueError, TypeError, KeyError, AttributeError):
            lines = []
        if lines:
            total = sum(i["price"] * q for i, q in lines)
            with transaction.atomic():
                order = form.save(commit=False)
                order.total, order.advance = total, (total * PaymentSettings.load().advance_percent + 99) // 100
                order.save()
                for i, q in lines:
                    order.lines.create(label=i["label"], price=i["price"], quantity=q)
            return redirect(f"/pay/{order.token}/?new=1")
        error = "Your cart changed. Please check it and try again."
    return render(request, "cart.html", {"catalogue": items, "form": form, "error": error,
        "percent": PaymentSettings.load().advance_percent})

def whatsapp_message(order):
    return "\n".join(["Hi CraWings, I'd like to order:",
        *[f"{l.quantity} x {l.label} = ₹{l.price * l.quantity}" for l in order.lines.all()],
        f"Total: ₹{order.total}", "",
        f"Name: {order.name}", f"Date needed: {order.date_needed:%Y-%m-%d}",
        f"Address: {order.address}", f"Notes: {order.notes or 'none'}",
        f"Order No: {order.pk}", f"UPI reference: {order.utr}"])

def pay(request, token):
    order, error = get_object_or_404(Order, token=token), ""
    if request.method == "POST" and order.status == "new":
        utr = request.POST.get("utr", "").replace(" ", "")
        if not (len(utr) == 12 and utr.isdigit()):
            error = "Enter the 12-digit UPI reference number from your payment app."
        elif used := Order.objects.filter(utr=utr).first():
            order.reuse_warning = f"Tried reference {utr}, already used on order #{used.pk}"
            order.save(update_fields=["reuse_warning"])
            error = "That reference number has already been used."
        else:
            order.utr, order.status = utr, "paid"
            order.save(update_fields=["utr", "status"])
            return redirect("pay", token=order.token)
    return render(request, "pay.html", {"order": order, "error": error,
        "pay": PaymentSettings.load(), "message": whatsapp_message(order)})
