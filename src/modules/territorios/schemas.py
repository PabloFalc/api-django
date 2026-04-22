from ninja.orm import create_schema

from .models import Territorios

TerritorioOut = create_schema(Territorios)

TerritorioCreate = create_schema(Territorios, fields=["name", "cidade"])

TerritorioUpdate = create_schema(
    Territorios, fields=["name", "cidade"], optional_fields=["name", "cidade"]
)
