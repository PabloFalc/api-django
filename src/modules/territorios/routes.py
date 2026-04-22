from ninja import Router, Status
from ninja.errors import HttpError

from src.core.types.http_error_schema import ErrorShema
from src.core.types.route_entry import RouteEntry

from .models import Territorios
from .schemas import TerritorioCreate, TerritorioOut, TerritorioUpdate

router = Router()

territoriosRoute = RouteEntry(
    prefix="/territorios", router=router, tags=["territorios"]
)


@router.post("/", response={201: TerritorioOut, 404: ErrorShema})
def create(request, payload: TerritorioCreate):

    territorio = Territorios.objects.create(name=payload.name)

    return Status(201, territorio)


@router.get("/{id}", response={200: TerritorioOut, 404: ErrorShema})
def get_one(request, id: int):

    territorio = Territorios.objects.filter(id=id).first()

    if not territorio:
        raise HttpError(404, "Território não encontrado")

    return territorio


@router.get("/", response=list[TerritorioOut])
def list_all(request, name: str = None):

    query = Territorios.objects.all()

    if name:
        query = query.filter(name__icontains=name)

    return query


@router.put("/{id}", response={200: TerritorioOut, 404: ErrorShema})
def update(request, id: int, payload: TerritorioUpdate):

    territorio = Territorios.objects.filter(id=id).first()

    if not territorio:
        raise HttpError(404, "Território não encontrado")

    if payload.name is not None:
        territorio.name = payload.name

    territorio.save()
    return territorio


@router.delete("/{id}", response={204: None, 404: ErrorShema})
def delete(request, id: int):

    territorio = Territorios.objects.filter(id=id).first()

    if not territorio:
        raise HttpError(404, "Território não encontrado")

    territorio.delete()

    return Status(204, None)
