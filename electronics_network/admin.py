from django.contrib import admin  # noqa
from django.urls import reverse
from django.utils.html import format_html

from electronics_network.models import DistributorNode


@admin.register(DistributorNode)
class NetworkNodeAdmin(admin.ModelAdmin):
    list_display = ["name", "level", "city", "supplier_link", "debt", "created_at"]
    list_filter = ["city", "country", "level"]
    search_fields = ["name", "city"]
    actions = ["clear_debt"]

    def supplier_link(self, obj):
        if obj.supplier:
            return format_html(
                '<a href="{}">{}</a>',
                reverse("admin:network_networknode_change", args=[obj.supplier.id]),
                obj.supplier.name,
            )
        return "-"

    supplier_link.short_description = "Поставщик"

    def clear_debt(self, request, queryset):
        updated = queryset.update(debt=0)
        self.message_user(request, f"Задолженность очищена для {updated} объектов")

    clear_debt.short_description = "Очистить задолженность перед поставщиком"
