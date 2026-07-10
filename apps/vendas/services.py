"""Regra de negócio central: finalizar uma venda.

Ao finalizar, o sistema valida o estoque, dá baixa automática e registra tudo de
forma ATÔMICA. Regra dos requisitos: NÃO permitir estoque negativo.
"""
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.catalogo.models import Produto
from apps.estoque.models import MovimentacaoEstoque
from .models import Venda, ItemVenda


class EstoqueInsuficiente(ValidationError):
    """Erro de negócio: tentar vender mais do que há em estoque.
    A view captura essa exceção e mostra a mensagem ao usuário."""


@transaction.atomic  # tudo dentro é uma transação: qualquer erro desfaz a venda inteira
def finalizar_venda(usuario, forma_pagamento, itens):
    """Cria a venda, valida o estoque e dá baixa — de forma atômica.

    'itens' é uma lista de dicts: [{'produto_id': 1, 'quantidade': 3}, ...].
    Retorna a Venda criada; levanta EstoqueInsuficiente se faltar produto.
    """
    venda = Venda.objects.create(usuario=usuario, forma_pagamento=forma_pagamento)
    total = 0

    for item in itens:
        # Trava a linha do produto (evita duas vendas simultâneas venderem o mesmo estoque).
        produto = Produto.objects.select_for_update().get(pk=item['produto_id'])
        qtd = item['quantidade']

        # VALIDAÇÃO NO SERVIDOR: nunca confiar só no front-end.
        if qtd > produto.quantidade_estoque:
            # Exceção dentro do @atomic -> rollback: a venda e itens já criados somem.
            raise EstoqueInsuficiente(
                f'Estoque insuficiente para {produto.nome}: '
                f'há {produto.quantidade_estoque}, pedido {qtd}.'
            )

        # Item com preço fotografado no momento da venda (padrão Snapshot).
        ItemVenda.objects.create(
            venda=venda, produto=produto,
            quantidade=qtd, preco_unitario=produto.preco_venda,
        )

        # Dá baixa no estoque e registra no livro-razão (movimentação de SAÍDA).
        produto.quantidade_estoque -= qtd
        produto.save(update_fields=['quantidade_estoque'])
        MovimentacaoEstoque.objects.create(
            produto=produto, usuario=usuario,
            tipo=MovimentacaoEstoque.Tipo.SAIDA,
            quantidade=qtd, origem=f'Venda #{venda.pk}',
        )

        total += qtd * produto.preco_venda

    venda.total = total
    venda.save(update_fields=['total'])
    return venda
