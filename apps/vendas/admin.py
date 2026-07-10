from django.contrib import admin

from .models import Venda, ItemVenda


class ItemVendaInline(admin.TabularInline):
    """Mostra os itens dentro da própria página da Venda (edição em linha)."""
    model = ItemVenda
    extra = 0


@admin.register(Venda)
class VendaAdmin(admin.ModelAdmin):
    list_display = ('id', 'data_hora', 'usuario', 'forma_pagamento', 'total')
    list_filter = ('forma_pagamento', 'data_hora')
    inlines = [ItemVendaInline]
    # Venda e total são resultado da regra de negócio (services.finalizar_venda),
    # não devem ser digitados à mão no admin.
    readonly_fields = ('total',)
