from django.contrib import admin
from django.urls import path
from django.views.generic import TemplateView
from shop import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("menu/", views.menu, name="menu"),
    path("menu/<slug:slug>/", views.category, name="category"),
    path("cart/", views.cart, name="cart"),
    path("pay/<uuid:token>/", views.pay, name="pay"),
    path("contact/", TemplateView.as_view(template_name="contact.html"), name="contact"),
]
