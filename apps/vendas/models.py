from django.db import models


class Venda(models.Model):
    """Cabeçalho da venda (padrão Header–Detail: uma Venda tem vários ItemVenda)."""

    class FormaPagamento(models.TextChoices):
        CARTAO = 'CARTAO', 'Cartão'
        PIX = 'PIX', 'PIX'
        DINHEIRO = 'DINHEIRO', 'Dinheiro'

    data_hora = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey('contas.Usuario', on_delete=models.PROTECT)  # quem registrou
    forma_pagamento = models.CharField(max_length=10, choices=FormaPagamento.choices)
    # Total gravado (não recalculado toda hora); preenchido ao finalizar a venda.
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        ordering = ['-data_hora']

    def __str__(self):
        return f'Venda #{self.pk} — R$ {self.total}'


class ItemVenda(models.Model):
    """Detalhe da venda: um produto e sua quantidade dentro de uma Venda."""
    venda = models.ForeignKey(
        Venda, on_delete=models.CASCADE, related_name='itens'
        # CASCADE: apagar a venda apaga seus itens (eles não existem sozinhos).
    )
    produto = models.ForeignKey('catalogo.Produto', on_delete=models.PROTECT)
    quantidade = models.PositiveIntegerField()
    # Preço "fotografado" na hora da venda (padrão Snapshot): se o preço do produto
    # mudar depois, o valor histórico desta venda continua correto.
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def subtotal(self):
        return self.quantidade * self.preco_unitario

    def __str__(self):
        return f'{self.quantidade} × {self.produto}'
