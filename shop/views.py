import re
from django.contrib.staticfiles import finders
from django.http import Http404
from django.shortcuts import render
from django.utils.text import slugify
from .models import Item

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

def cart(request):
    catalogue = {}
    for i in available():
        size = SIZE.match(i.category.name)
        label = f"{i.name} cake, {size.group(1)}" if size else f"{i.name} ({i.category.name})"
        catalogue[i.id] = {"label": label, "price": i.price}
    return render(request, "cart.html", {"catalogue": catalogue})
