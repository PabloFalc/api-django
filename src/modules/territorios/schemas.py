from ninja import ModelSchema

from .models import Territorios


class TerritorioOut(ModelSchema):
    class Meta:
        model = Territorios
        fields = "__all__"


class TerritorioCreate(ModelSchema):
    class Meta:
        model = Territorios
        fields = ["name", "cidade"]


class TerritorioUpdate(ModelSchema):
    class Meta:
        model = Territorios
        fields = ["name", "cidade"]
