from ninja import Router
from ninja.errors import HttpError

from src.core.types.route_entry import RouteEntry
from src.modules.territorios.models import Territorios

from .models import Cidades
from .schemas import CidadeCreate, CidadeOut, CidadeUpdate

router = Router()

cidadesRoute = RouteEntry(prefix="/cidades", router=router, tags=["cidades"])


@router.post("/", response=CidadeOut)
def create(request, payload: CidadeCreate):  # pyright: ignore[reportInvalidTypeForm]
    territorio = Territorios.objects.filter(id=payload.territorio_id).first()

    if not territorio:
        raise HttpError(message="Território não encontrado", status_code=404)

    cidade = Cidades.objects.create(
        codigo_ibge=payload.codigo_ibge, nome=payload.nome, territorio=territorio
    )

    return cidade


@router.get("/", response=list[CidadeOut])
def list_all(request, nome: str = None, territorio_id: int = None):
    query = Cidades.objects.select_related("territorio").all()

    if nome:
        query = query.filter(nome__icontains=nome)

    if territorio_id:
        query = query.filter(territorio_id=territorio_id)

    return query


@router.get("/{codigo_ibge}", response=CidadeOut)
def get_one(request, codigo_ibge: int):
    cidade = (
        Cidades.objects.select_related("territorio")
        .filter(codigo_ibge=codigo_ibge)
        .first()
    )

    if not cidade:
        raise HttpError(404, "Cidade não encontrada")

    return cidade


@router.put("/{codigo_ibge}", response=CidadeOut)
def update(request, codigo_ibge: int, payload: CidadeUpdate):
    cidade = Cidades.objects.filter(codigo_ibge=codigo_ibge).first()

    if not cidade:
        raise HttpError(404, "Cidade não encontrada")

    if payload.nome:
        cidade.nome = payload.nome

    if payload.territorio_id:
        territorio = Territorios.objects.filter(id=payload.territorio_id).first()

        if not territorio:
            raise HttpError(404, "Território não encontrado")

        cidade.territorio = territorio

    cidade.save()
    return cidade


@router.delete("/{codigo_ibge}")
def delete(request, codigo_ibge: int):
    cidade = Cidades.objects.filter(codigo_ibge=codigo_ibge).first()

    if not cidade:
        raise HttpError(404, "Cidade não encontrada")

    cidade.delete()
    return None
