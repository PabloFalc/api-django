import pytest
from django.test import Client

from src.modules.territorios.models import Territorios

client = Client()


@pytest.mark.django_db
def test_criar_territorio():

    payload = {"name": "Norte"}

    response = client.post(
        "/api/territorios/", data=payload, content_type="application/json"
    )

    assert response.status_code == 201

    data = response.json()
    assert data["name"] == "Norte"
    assert Territorios.objects.count() == 1


@pytest.mark.django_db
def test_listar_territorios():

    t1 = Territorios.objects.create(name="Norte")
    t2 = Territorios.objects.create(name="Sul")

    response = client.get("/api/territorios/")

    assert response.status_code == 200

    data = response.json()

    nomes = [t["name"] for t in data]

    assert t1.name in nomes
    assert t2.name in nomes


@pytest.mark.django_db
def test_filtrar_por_nome():

    Territorios.objects.create(name="Nordeste")
    Territorios.objects.create(name="Sudeste")

    response = client.get("/api/territorios/?name=Nord")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["name"] == "Nordeste"


@pytest.mark.django_db
def test_territorio_nao_encontrado():

    response = client.get("/api/territorios/999")

    assert response.status_code == 404


@pytest.mark.django_db
def test_atualizar_territorio():

    territorio = Territorios.objects.create(name="Antigo")

    response = client.put(
        f"/api/territorios/{territorio.id}",
        data={"name": "Atualizado"},
        content_type="application/json",
    )

    assert response.status_code == 200

    territorio.refresh_from_db()

    assert territorio.name == "Atualizado"


@pytest.mark.django_db
def test_deletar_territorio():

    territorio = Territorios.objects.create(name="Excluir")

    response = client.delete(f"/api/territorios/{territorio.id}")

    assert response.status_code == 204
    assert Territorios.objects.count() == 0
