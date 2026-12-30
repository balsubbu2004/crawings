import base64
from django import forms
from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Item, Order, OrderLine, PaymentSettings

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "note", "order"]

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "price", "available"]
    list_editable = ["price", "available"]
    list_filter = ["category"]

class LineInline(admin.TabularInline):
    model = OrderLine
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "date_needed", "total", "advance", "utr", "status", "warning", "whatsapp"]
    readonly_fields = ["reuse_warning"]
    list_filter = ["status", "date_needed"]
    search_fields = ["name", "phone", "utr"]
    inlines = [LineInline]
    actions = ["confirm"]

    @admin.display(description="Warning")
    def warning(self, order):
        if not order.reuse_warning:
            return ""
        return format_html('<b style="color:#c00">⚠ {}</b>', order.reuse_warning)

    @admin.display(description="WhatsApp")
    def whatsapp(self, order):
        return format_html('<a href="https://wa.me/91{}">{}</a>', order.phone, order.phone)

    @admin.action(description="Payment received: confirm selected orders")
    def confirm(self, request, queryset):
        queryset.filter(status="paid").update(status="confirmed")

class PaymentForm(forms.ModelForm):
    qr_image = forms.FileField(label="Upload UPI QR code (PNG or JPG)", required=False)

    class Meta:
        model = PaymentSettings
        fields = "__all__"

    def clean_qr_image(self):
        f = self.cleaned_data.get("qr_image")
        if not f:
            return ""
        if f.size > 1024 * 1024:
            raise forms.ValidationError("Use an image smaller than 1 MB.")
        raw = f.read()
        kind = ("png" if raw.startswith(b"\x89PNG") else
                "jpeg" if raw.startswith(b"\xff\xd8\xff") else None)
        if not kind:
            raise forms.ValidationError("Only PNG or JPG images work.")
        return f"data:image/{kind};base64,{base64.b64encode(raw).decode()}"

@admin.register(PaymentSettings)
class PaymentAdmin(admin.ModelAdmin):
    form = PaymentForm
    fields = ["advance_percent", "upi_id", "upi_name", "qr_image", "current_qr", "refund_policy"]
    readonly_fields = ["current_qr"]

    @admin.display(description="Current QR code")
    def current_qr(self, obj):
        if not obj or not obj.qr_data:
            return "None yet"
        return format_html('<img src="{}" width="200" alt="Current QR">', obj.qr_data)

    def save_model(self, request, obj, form, change):
        if form.cleaned_data.get("qr_image"):
            obj.qr_data = form.cleaned_data["qr_image"]
        super().save_model(request, obj, form, change)

    def has_add_permission(self, request):
        return not PaymentSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
