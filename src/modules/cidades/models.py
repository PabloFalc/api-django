from django.db import models

from src.modules.territorios.models import Territorios


class Cidades(models.Model):
    codigo_ibge = models.BigAutoField(primary_key=True)
    nome = models.CharField(max_length=150)

    territorio = models.ForeignKey(
        Territorios,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="cidades",
    )
