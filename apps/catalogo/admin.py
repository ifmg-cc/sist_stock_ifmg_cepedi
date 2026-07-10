from django.contrib import admin

from .models import Categoria, Produto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nome',)


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'categoria', 'preco_venda', 'quantidade_estoque', 'estoque_baixo', 'ativo')
    list_filter = ('categoria', 'ativo')  # filtros na barra lateral
    search_fields = ('nome',)             # caixa de busca por nome
    # Estoque é gerido por movimentações; evita edição manual acidental aqui.
    readonly_fields = ('quantidade_estoque',)
