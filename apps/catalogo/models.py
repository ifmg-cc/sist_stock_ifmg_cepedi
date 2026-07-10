from django.db import models


class Categoria(models.Model):
    """Agrupa produtos (ex.: cerveja, refrigerante, água, vinho, pizza)."""
    nome = models.CharField(max_length=50, unique=True)

    class Meta:
        verbose_name_plural = 'categorias'  # nome correto no plural no admin

    def __str__(self):
        return self.nome


class Produto(models.Model):
    nome = models.CharField(max_length=100)
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,  # impede apagar categoria que ainda tem produtos
        related_name='produtos',
    )
    # DecimalField (não Float!) para dinheiro: evita erro de arredondamento.
    preco_venda = models.DecimalField(max_digits=10, decimal_places=2)
    custo_medio = models.DecimalField(max_digits=10, decimal_places=2)
    # Estoque atual: NUNCA editar direto no código; sempre via MovimentacaoEstoque.
    quantidade_estoque = models.PositiveIntegerField(default=0)
    # Abaixo (ou igual) a isto, o produto é destacado como "estoque baixo".
    estoque_minimo = models.PositiveIntegerField(default=0)
    ativo = models.BooleanField(default=True)  # exclusão lógica: some da tela, fica no histórico

    @property
    def estoque_baixo(self) -> bool:
        """Usado pelo dashboard/estoque para o aviso visual."""
        return self.quantidade_estoque <= self.estoque_minimo

    def __str__(self):
        return self.nome
