from django.shortcuts import get_object_or_404
from ninja import Router, Status
from ninja.errors import HttpError

from src.core.types.http_error_schema import ErrorShema
from src.core.types.route_entry import RouteEntry
from src.modules.territorios.models import Territorios

from .models import Cidades
from .schemas import CidadeCreate, CidadeOut, CidadeUpdate

router = Router()

cidadesRoute = RouteEntry(prefix="/cidades", router=router, tags=["cidades"])


@router.post(
    "/",
    response={
        201: CidadeOut,
    },
)
@router.post("/", response={201: CidadeOut})
def create(request, payload: CidadeCreate):

    territorio = None

    if payload.territorio_id:
        territorio = get_object_or_404(Territorios, id=payload.territorio_id)

    cidade = Cidades.objects.create(
        codigo_ibge=payload.codigo_ibge, nome=payload.nome, territorio=territorio
    )

    return Status(201, cidade)


@router.get("/", response=list[CidadeOut])
def list_all(
    request,
    nome: str = None,
    territorio_id: int = None,
    limit: int = None,
    offset: int = None,
):

    query = Cidades.objects.select_related("territorio")

    if nome:
        query = query.filter(nome__icontains=nome)

    if territorio_id:
        query = query.filter(territorio_id=territorio_id)

    if offset:
        query = query[offset:]

    if limit:
        query = query[:limit]

    return query


@router.get("/{codigo_ibge}", response={200: CidadeOut, 404: ErrorShema})
def get_one(request, codigo_ibge: int):

    cidade = (
        Cidades.objects.select_related("territorio")
        .filter(codigo_ibge=codigo_ibge)
        .first()
    )

    if not cidade:
        raise HttpError(404, "Cidade não encontrada")

    return cidade


@router.put("/{codigo_ibge}", response={200: CidadeOut, 404: ErrorShema})
def update(request, codigo_ibge: int, payload: CidadeUpdate):

    cidade = Cidades.objects.filter(codigo_ibge=codigo_ibge).first()

    if not cidade:
        raise HttpError(404, "Cidade não encontrada")

    if payload.nome:
        cidade.nome = payload.nome

    if payload.territorio_id:
        territorio = get_object_or_404(Territorios, id=payload.territorio_id)
        cidade.territorio = territorio

    cidade.save()

    return cidade


@router.delete("/{codigo_ibge}", response={204: None, 404: ErrorShema})
def delete(request, codigo_ibge: int):

    cidade = Cidades.objects.filter(codigo_ibge=codigo_ibge).first()

    if not cidade:
        raise HttpError(404, "Cidade não encontrada")

    cidade.delete()

    return Status(204, None)
