from ninja.orm import create_schema

from .models import Cidades

CidadeOut = create_schema(Cidades)

CidadeCreate = create_schema(Cidades, fields=["codigo_ibge", "nome"])

CidadeUpdate = create_schema(
    Cidades, fields=["codigo_ibge", "nome"], optional_fields=["codigo_ibge", "nome"]
)
