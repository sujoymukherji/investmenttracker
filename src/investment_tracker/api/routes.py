from __future__ import annotations

from collections.abc import Callable
from typing import Any

from fastapi import Depends, FastAPI, Response, status

from investment_tracker.api.dependencies import get_store
from investment_tracker.api.resources import ApiResource, RESOURCES
from investment_tracker.db import DuckDbStore
from investment_tracker.db.repository import CrudRepository


def _repo_dependency(resource: ApiResource) -> Callable[[DuckDbStore], CrudRepository]:
    def repository(store: DuckDbStore = Depends(get_store)) -> CrudRepository:
        return CrudRepository(store, resource.spec)

    return repository


def register_crud_routes(app: FastAPI) -> None:
    for resource in RESOURCES:
        register_resource_routes(app, resource)


def register_resource_routes(app: FastAPI, resource: ApiResource) -> None:
    repository = _repo_dependency(resource)
    base_path = f"/api/v1{resource.path}"

    def list_items(limit: int = 100, offset: int = 0, repo: CrudRepository = Depends(repository)):
        return repo.list(limit=limit, offset=offset)

    def get_item(item_id: str, repo: CrudRepository = Depends(repository)):
        return repo.get(item_id)

    def create_item(payload: Any, repo: CrudRepository = Depends(repository)):
        return repo.create(payload.model_dump(exclude_unset=True))

    def update_item(item_id: str, payload: Any, repo: CrudRepository = Depends(repository)):
        return repo.update(item_id, payload.model_dump(exclude_unset=True))

    def delete_item(item_id: str, repo: CrudRepository = Depends(repository)):
        repo.delete(item_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    create_item.__annotations__["payload"] = resource.create_model
    update_item.__annotations__["payload"] = resource.update_model

    app.add_api_route(
        base_path,
        list_items,
        methods=["GET"],
        response_model=list[resource.read_model],
        tags=[resource.tag],
        name=f"list_{resource.tag}",
    )
    app.add_api_route(
        f"{base_path}/{{item_id}}",
        get_item,
        methods=["GET"],
        response_model=resource.read_model,
        tags=[resource.tag],
        name=f"get_{resource.tag}",
    )
    app.add_api_route(
        base_path,
        create_item,
        methods=["POST"],
        response_model=resource.read_model,
        status_code=status.HTTP_201_CREATED,
        tags=[resource.tag],
        name=f"create_{resource.tag}",
    )
    app.add_api_route(
        f"{base_path}/{{item_id}}",
        update_item,
        methods=["PATCH"],
        response_model=resource.read_model,
        tags=[resource.tag],
        name=f"update_{resource.tag}",
    )
    app.add_api_route(
        f"{base_path}/{{item_id}}",
        delete_item,
        methods=["DELETE"],
        status_code=status.HTTP_204_NO_CONTENT,
        tags=[resource.tag],
        name=f"delete_{resource.tag}",
    )

