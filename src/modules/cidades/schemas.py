from ninja import Schema

from src.modules.territorios.schemas import TerritorioOut


class CidadeOut(Schema):
    codigo_ibge: int
    nome: str
    territorio: TerritorioOut | None = None


class CidadeCreate(Schema):
    codigo_ibge: int
    nome: str
    territorio_id: int | None = None


class CidadeUpdate(Schema):
    nome: str | None = None
    territorio_id: int | None = None
