from django.db import models

from src.modules.cidades.models import Cidades


class Territorios(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=150)
    cidade = models.OneToOneField(
        Cidades,
        on_delete=models.SET_NULL,
        related_name="territorio",
        blank=True,
        null=True,
    )
