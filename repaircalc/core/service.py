"""Оркестратор розрахунку: calculate_room(room, items) -> CalcResult."""
from decimal import Decimal

from . import explain, pricing
from .geometry import compute_geometry
from .laminate import calc_laminate
from .models import CalcResult, Item, ItemResult, Room
from .paint import calc_paint
from .tile import calc_tile
from .wallpaper import calc_wallpaper


def _calc_item(item: Item, room: Room, geo) -> tuple[dict, int, str]:
    """Розрахунок однієї позиції: (quantity, packs, explanation)."""
    if item.kind == "tile":
        pieces, packs, area, module, factor = calc_tile(item.spec, geo, item.surface, item.layout, item.waste_percent)
        text = explain.explain_tile(area, factor, module, pieces, item.spec.pcs_per_box, packs)
        return {"pieces": pieces, "packs": packs}, packs, text
    if item.kind == "paint":
        liters, cans, q, factor, can_l = calc_paint(item.spec, geo, item.layers, item.waste_percent)
        text = explain.explain_paint(geo.wall_area, item.layers, q, factor, liters, can_l, cans)
        return {"liters": explain.fmt(liters, 3).replace(",", "."), "packs": cans}, cans, text
    if item.kind == "wallpaper":
        strips, per_roll, rolls, strip_len, roll_len, roll_w = calc_wallpaper(item.spec, geo, room.height)
        text = explain.explain_wallpaper(geo.perimeter - geo.door_width, roll_w, strips, roll_len, strip_len, per_roll, rolls)
        return {"strips": strips, "strips_per_roll": per_roll, "packs": rolls}, rolls, text
    area, packs, factor, pack_area = calc_laminate(item.spec, geo, item.layout, item.waste_percent)
    text = explain.explain_laminate(geo.floor_area, factor, area, pack_area, packs)
    return {"area_m2": explain.fmt(area, 2).replace(",", "."), "packs": packs}, packs, text


def calculate_room(room: Room, items: list[Item]) -> CalcResult:
    geo = compute_geometry(room)
    results: list[ItemResult] = []
    for item in items:
        quantity, packs, text = _calc_item(item, room, geo)
        cost = pricing.item_cost(packs, item.price_kop)
        results.append(ItemResult(item.kind, item.material_id, quantity, packs, cost, text))
    total, complete = pricing.total_cost([r.cost_kop for r in results])
    return CalcResult(geo, results, total, complete)
