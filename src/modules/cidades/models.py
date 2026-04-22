from django.db import models


class Cidades(models.Model):
    codigo_ibge = models.BigAutoField(primary_key=True)
    nome = models.CharField(max_length=150)
