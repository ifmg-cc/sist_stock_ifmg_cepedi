from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    """Reaproveita o admin padrão de usuário e acrescenta o campo 'papel'."""
    # Colunas mostradas na listagem 
    list_display = ('email', 'username', 'papel', 'is_staff')
    # Ordena a listagem pelo e-mail em vez do username.
    ordering = ('email',)
    # Adiciona a seção "Papel" ao formulário herdado do UserAdmin.
    fieldsets = UserAdmin.fieldsets + (('Papel', {'fields': ('papel',)}),)
    # No formulário de criação, o UserAdmin padrão só pede username + senha.
    # Como o e-mail é obrigatório (é o login), ele é incluído aqui.
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('email',)}),
    )
