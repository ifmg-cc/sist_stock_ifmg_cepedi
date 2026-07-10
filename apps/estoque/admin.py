from django.contrib import admin

from .models import MovimentacaoEstoque


@admin.register(MovimentacaoEstoque)
class MovimentacaoEstoqueAdmin(admin.ModelAdmin):
    list_display = ('data_hora', 'produto', 'tipo', 'quantidade', 'usuario', 'origem')
    list_filter = ('tipo', 'data_hora')
    search_fields = ('produto__nome',)  # busca pelo nome do produto relacionado
    # O livro-razão é um histórico: registros não devem ser alterados depois de criados.
    readonly_fields = ('data_hora',)
