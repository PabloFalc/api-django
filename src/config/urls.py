from django.urls import path

from src.api import api
from src.core.types.route_entry import RouteEntry

routes: list[RouteEntry] = []

for route in routes:
    api.add_router(route["prefix"], route["router"], tags=route.get("tags"))

urlpatterns = [path("api/", api.urls)]
