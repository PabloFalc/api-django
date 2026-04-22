from django.db import models


class Territorios(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=150)
