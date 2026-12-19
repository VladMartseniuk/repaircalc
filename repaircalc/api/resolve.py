"""Перетворення запиту API на об'єкти підсистеми розрахунку (з довідником)."""
from decimal import Decimal

from ..core import models
from ..core.errors import DomainError
from ..core.explain import fmt
from ..db import repository
from ..db.repository import SPEC_TABLES

SPEC_CLASSES = {
    "tile": models.TileSpec,
    "paint": models.PaintSpec,
    "wallpaper": models.WallpaperSpec,
    "laminate": models.LaminateSpec,
}


def to_room(req_room) -> models.Room:
    openings = tuple(models.Opening(o.kind, o.width_m, o.height_m) for o in req_room.openings)
    return models.Room(req_room.length_m, req_room.width_m, req_room.height_m, openings)


def resolve_item(conn, index: int, it) -> models.Item:
    base: dict = {}
    price = None
    if it.material_id is not None:
        material = repository.get_material(conn, it.material_id)
        if material is None or material["kind"] != it.kind:
            raise DomainError(
                "UNKNOWN_MATERIAL",
                f"Матеріал {it.material_id} типу {it.kind} не знайдено в довіднику",
                f"items[{index}].material_id",
                status=404,
            )
        base, price = dict(material["spec"]), material["price_kop"]
    if it.spec is not None:
        base.update({k: v for k, v in it.spec.model_dump().items() if v is not None})
    missing = [c for c in SPEC_TABLES[it.kind][1] if c not in base]
    if missing:
        raise DomainError(
            "VALIDATION_ERROR", "Не вистачає характеристик матеріалу: " + ", ".join(missing), f"items[{index}].spec"
        )
    if it.price_kop is not None:
        price = it.price_kop
    return models.Item(
        kind=it.kind,
        spec=SPEC_CLASSES[it.kind](**base),
        price_kop=price,
        surface=getattr(it, "surface", "floor"),
        layout=getattr(it, "layout", "straight"),
        layers=getattr(it, "layers", 2),
        waste_percent=getattr(it, "waste_percent", None),
        material_id=it.material_id,
    )


def to_items(conn, req_items) -> list[models.Item]:
    return [resolve_item(conn, i, it) for i, it in enumerate(req_items)]


def result_to_dict(result: models.CalcResult) -> dict:
    g = result.geometry
    return {
        "room": {
            "floor_area_m2": fmt(g.floor_area, 2).replace(",", "."),
            "perimeter_m": fmt(g.perimeter, 2).replace(",", "."),
            "wall_area_m2": fmt(g.wall_area, 2).replace(",", "."),
        },
        "items": [
            {"kind": r.kind, "material_id": r.material_id, "quantity": r.quantity,
             "cost_kop": r.cost_kop, "explanation": r.explanation}
            for r in result.items
        ],
        "total_kop": result.total_kop,
        "prices_complete": result.prices_complete,
    }
