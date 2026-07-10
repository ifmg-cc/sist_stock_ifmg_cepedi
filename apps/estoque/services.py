"""Regras de negócio do estoque.

Toda alteração de quantidade passa por aqui e gera uma MovimentacaoEstoque
(livro-razão), garantindo rastreabilidade e mantendo o estoque sempre consistente.
"""
from django.db import transaction

from apps.catalogo.models import Produto
from .models import MovimentacaoEstoque


@transaction.atomic  # ou grava tudo (movimentação + novo estoque), ou nada (rollback)
def registrar_entrada(produto, usuario, quantidade, origem='Reposição'):
    """Reposição de mercadoria: SOMA ao estoque e registra uma ENTRADA."""
    # select_for_update() trava a linha do produto até o fim da transação,
    # evitando corrida entre duas operações simultâneas sobre o mesmo produto.
    produto = Produto.objects.select_for_update().get(pk=produto.pk)
    produto.quantidade_estoque += quantidade
    produto.save(update_fields=['quantidade_estoque'])  # atualiza só a coluna necessária
    return MovimentacaoEstoque.objects.create(
        produto=produto, usuario=usuario,
        tipo=MovimentacaoEstoque.Tipo.ENTRADA,
        quantidade=quantidade, origem=origem,
    )


@transaction.atomic
def registrar_ajuste(produto, usuario, nova_quantidade, origem='Contagem física'):
    """Ajuste por contagem física: DEFINE a quantidade correta e registra a
    diferença (positiva ou negativa) como AJUSTE."""
    produto = Produto.objects.select_for_update().get(pk=produto.pk)
    diferenca = nova_quantidade - produto.quantidade_estoque  # o quanto mudou
    produto.quantidade_estoque = nova_quantidade
    produto.save(update_fields=['quantidade_estoque'])
    return MovimentacaoEstoque.objects.create(
        produto=produto, usuario=usuario,
        tipo=MovimentacaoEstoque.Tipo.AJUSTE,
        quantidade=diferenca, origem=origem,
    )
