from ninja import Router
from ninja.errors import HttpError

from src.core.types.route_entry import RouteEntry
from src.modules.cidades.models import Cidades
from src.modules.territorios.models import Territorios

from .models import Territorios
from .schemas import TerritorioCreate, TerritorioOut, TerritorioUpdate

router = Router()

territoriosRoute = RouteEntry(prefix="/territorios", router=router, tags=["territorio"])


@router.post("/", response=TerritorioOut)
def create(request, payload: TerritorioCreate):

    cidade = None
    if payload.cidade:
        cidade = Cidades.objects.filter(codigo_ibge=payload.cidade).first()

        if not cidade:
            raise HttpError(404, "Cidade não encontrada")

    territorio = Territorios.objects.create(name=payload.name, cidade=cidade)

    return territorio


@router.get("/", response=list[TerritorioOut])
def list_all(request, name: str = None, cidade_id: int = None):

    query = Territorios.objects.select_related("cidade").all()

    if name:
        query = query.filter(name__icontains=name)

    if cidade_id:
        query = query.filter(cidade_id=cidade_id)

    return query


@router.put("/{id}", response=TerritorioOut)
def update(request, id: int, payload: TerritorioUpdate):

    territorio = Territorios.objects.filter(id=id).first()

    if not territorio:
        raise HttpError(404, "Território não encontrado")

    if payload.name is not None:
        territorio.name = payload.name

    if payload.cidade is not None:
        cidade = Cidades.objects.filter(id=payload.cidade).first()

        if not cidade:
            raise HttpError(404, "Cidade não encontrada")

        territorio.cidade = cidade

    territorio.save()
    return territorio


@router.delete("/{id}")
def delete(request, id: int):

    territorio = Territorios.objects.filter(id=id).first()

    if not territorio:
        raise HttpError(404, "Território não encontrado")

    territorio.delete()

    return
