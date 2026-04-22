import pytest
from django.test import Client

from src.modules.cidades.models import Cidades

client = Client()


@pytest.mark.django_db
def test_criar_cidade():
    payload = {"codigo_ibge": 1, "nome": "Fortaleza"}

    response = client.post(
        "/api/cidades/", data=payload, content_type="application/json"
    )

    assert response.status_code == 201

    data = response.json()
    assert data["nome"] == "Fortaleza"
    assert Cidades.objects.count() == 1


@pytest.mark.django_db
def test_listar_cidades():

    cidade1 = Cidades.objects.create(codigo_ibge=100001, nome="Fortaleza")
    cidade2 = Cidades.objects.create(codigo_ibge=100002, nome="Teresina")

    response = client.get("/api/cidades/")

    assert response.status_code == 200

    data = response.json()

    codigos = [c["codigo_ibge"] for c in data]

    assert cidade1.codigo_ibge in codigos
    assert cidade2.codigo_ibge in codigos


@pytest.mark.django_db
def test_filtrar_por_nome():
    Cidades.objects.create(codigo_ibge=1, nome="Fortaleza")
    Cidades.objects.create(codigo_ibge=2, nome="Teresina")

    response = client.get("/api/cidades/?nome=Fort")

    assert response.status_code == 200

    data = response.json()
    assert len(data) == 1
    assert data[0]["nome"] == "Fortaleza"


@pytest.mark.django_db
def test_cidade_nao_encontrada():
    response = client.get("/api/cidades/999")

    assert response.status_code == 404


@pytest.mark.django_db
def test_atualizar_cidade():

    cidade = Cidades.objects.create(codigo_ibge=9999992, nome="Fortaleza")

    response = client.put(
        f"/api/cidades/{cidade.codigo_ibge}",
        data={"nome": "Teresina"},
        content_type="application/json",
    )

    assert response.status_code == 200

    cidade.refresh_from_db()

    assert cidade.nome == "Teresina"


@pytest.mark.django_db
def test_deletar_cidade():
    cidade = Cidades.objects.create(codigo_ibge=1, nome="Fortaleza")

    response = client.delete(f"/api/cidades/{cidade.codigo_ibge}")

    assert response.status_code == 204
    assert Cidades.objects.count() == 0
