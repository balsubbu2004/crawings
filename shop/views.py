from django.db.models import Prefetch
from django.shortcuts import render
from .models import Category, Item

def menu(request):
    items = Prefetch("items", queryset=Item.objects.filter(available=True))
    return render(request, "menu.html", {"categories": Category.objects.prefetch_related(items)})
