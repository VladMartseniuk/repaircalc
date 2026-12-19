"""Маршрути REST API (таблиця 10 у ЛР4)."""
from typing import Literal

from fastapi import APIRouter, Depends, Request

from ..core.errors import DomainError
from ..core.service import calculate_room
from ..db import database, repository
from . import resolve
from .schemas import CalcOut, CalcRequest, MaterialIn, PriceIn

router = APIRouter(prefix="/api")


def get_conn(request: Request):
    conn = database.connect(request.app.state.db_path)
    try:
        yield conn
    finally:
        conn.close()


def _run(conn, req: CalcRequest) -> dict:
    room = resolve.to_room(req.room)
    items = resolve.to_items(conn, req.items)
    return resolve.result_to_dict(calculate_room(room, items))


@router.post("/calculate", response_model=CalcOut, summary="Розрахунок без збереження")
def calculate(req: CalcRequest, conn=Depends(get_conn)):
    return _run(conn, req)


@router.post("/calculations", status_code=201, summary="Розрахунок і збереження")
def create_calculation(req: CalcRequest, conn=Depends(get_conn)):
    result = _run(conn, req)
    calc_id = repository.save_calculation(conn, req.model_dump(mode="json"), result)
    return {"id": calc_id, **result}


@router.get("/calculations", summary="Список збережених розрахунків")
def list_calculations(conn=Depends(get_conn)):
    return repository.list_calculations(conn)


@router.get("/calculations/{calc_id}", summary="Збережений розрахунок")
def get_calculation(calc_id: int, conn=Depends(get_conn)):
    calc = repository.get_calculation(conn, calc_id)
    if calc is None:
        raise DomainError("CALCULATION_NOT_FOUND", f"Розрахунок {calc_id} не знайдено", "calc_id", status=404)
    return calc


@router.get("/materials", summary="Матеріали довідника")
def list_materials(kind: Literal["tile", "paint", "wallpaper", "laminate"] | None = None, conn=Depends(get_conn)):
    return repository.list_materials(conn, kind)


@router.get("/materials/{material_id}", summary="Один матеріал")
def get_material(material_id: int, conn=Depends(get_conn)):
    material = repository.get_material(conn, material_id)
    if material is None:
        raise DomainError("UNKNOWN_MATERIAL", f"Матеріал {material_id} не знайдено", "material_id", status=404)
    return material


@router.post("/materials", status_code=201, summary="Додати матеріал")
def add_material(body: MaterialIn, conn=Depends(get_conn)):
    return repository.add_material(conn, body.kind, body.name, body.price_kop, body.spec.model_dump())


@router.patch("/materials/{material_id}", summary="Змінити ціну матеріалу")
def patch_price(material_id: int, body: PriceIn, conn=Depends(get_conn)):
    material = repository.update_price(conn, material_id, body.price_kop)
    if material is None:
        raise DomainError("UNKNOWN_MATERIAL", f"Матеріал {material_id} не знайдено", "material_id", status=404)
    return material
