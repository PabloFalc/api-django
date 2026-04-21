from ninja import NinjaAPI

from src.config.env import env

is_production = env.NODE_ENV == "production"

api = NinjaAPI(
    title="Teste Técnico: Backend (Estágio) - SEPLAN-PI",
    description="Api escalável utilizando Python e Django para Teste Técnico Backend de estágio da SEPLAN-PI",
    docs_url=None if is_production else "/docs",
    openapi_url=None if is_production else "/openapi.json",
)
