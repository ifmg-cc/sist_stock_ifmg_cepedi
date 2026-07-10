from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    """Usuário do sistema. Estende o usuário padrão do Django (AbstractUser),
    herdando login, senha com hash e permissões, e adiciona o campo 'papel'."""

    class Papel(models.TextChoices):
        # TextChoices = enumeração do Django: ('valor gravado no banco', 'rótulo exibido').
        ADMIN = 'ADMIN', 'Administrador'
        FUNCIONARIO = 'FUNCIONARIO', 'Funcionário'

    papel = models.CharField(
        max_length=20,
        choices=Papel.choices,
        default=Papel.FUNCIONARIO,  # por segurança, novo usuário nasce com menos poder
    )
    # Redefine o e-mail para ser único (os requisitos pedem login por e-mail).
    email = models.EmailField('e-mail', unique=True)

    # Passa a autenticar pelo e-mail em vez do 'username'.
    # USERNAME_FIELD = campo usado no login e como identificador único da conta.
    USERNAME_FIELD = 'email'
    # REQUIRED_FIELDS = campos extras pedidos pelo 'createsuperuser' (além do
    # USERNAME_FIELD e da senha). O 'username' é mantido porque o AbstractUser ainda
    # o exige como obrigatório; não pode repetir o e-mail aqui.
    REQUIRED_FIELDS = ['username']

    @property
    def eh_admin(self) -> bool:
        """Atalho usado nas views/templates para liberar ações de gestão."""
        return self.papel == self.Papel.ADMIN

    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.get_papel_display()})'
    
