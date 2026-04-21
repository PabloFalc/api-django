from ninja import Router
from pydantic import BaseModel, ConfigDict


class RouteEntry(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    prefix: str
    router: Router
    tags: list[str] | None = None
