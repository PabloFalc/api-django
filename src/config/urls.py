from django.urls import path

from src.api import api
from src.core.types.route_entry import RouteEntry
from src.modules.cidades.routes import cidadesRoute
from src.modules.territorios.routes import territoriosRoute

routes: list[RouteEntry] = [cidadesRoute, territoriosRoute]

for route in routes:
    api.add_router(route.prefix, route.router, tags=route.tags)

urlpatterns = [path("api/", api.urls)]
