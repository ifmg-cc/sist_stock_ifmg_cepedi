from django.db import models


class MovimentacaoEstoque(models.Model):
    """Livro-razão do estoque: registra TODA alteração de quantidade (entrada,
    saída por venda, ajuste). Dá rastreabilidade — resolve o problema central do
    negócio: 'não há visibilidade do que sai do estoque'."""

    class Tipo(models.TextChoices):
        ENTRADA = 'ENTRADA', 'Entrada (reposição)'
        SAIDA = 'SAIDA', 'Saída (venda)'
        AJUSTE = 'AJUSTE', 'Ajuste (contagem física)'

    produto = models.ForeignKey(
        'catalogo.Produto', on_delete=models.PROTECT, related_name='movimentacoes'
    )
    usuario = models.ForeignKey('contas.Usuario', on_delete=models.PROTECT)  # quem fez
    tipo = models.CharField(max_length=10, choices=Tipo.choices)
    # Quantidade movimentada; o 'tipo' diz se o efeito foi somar ou subtrair.
    quantidade = models.IntegerField()
    data_hora = models.DateTimeField(auto_now_add=True)  # gravado uma vez, na criação
    origem = models.CharField(max_length=100, blank=True)  # ex.: 'Venda #12', 'Reposição'

    class Meta:
        ordering = ['-data_hora']  # lista sempre do mais recente para o mais antigo

    def __str__(self):
        return f'{self.get_tipo_display()} {self.quantidade} × {self.produto}'
