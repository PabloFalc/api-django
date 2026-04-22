from django.urls import path

from src.api import api
from src.core.types.route_entry import RouteEntry
from src.modules.cidades.routes import cidadesRoute

routes: list[RouteEntry] = [cidadesRoute]

for route in routes:
    api.add_router(route.prefix, route.router, tags=route.tags)

urlpatterns = [path("api/", api.urls)]
