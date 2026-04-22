from ninja import Schema


class TerritorioOut(Schema):
    id: int
    name: str | None = None


class TerritorioCreate(Schema):
    name: str


class TerritorioUpdate(Schema):
    name: str | None = None
