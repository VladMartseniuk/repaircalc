"""Плитка: модуль із швом, запас і кількість коробок."""
from decimal import Decimal

from .numeric import ceil_div
from .models import Geometry, TileSpec

DEFAULT_WASTE = {"straight": Decimal(10), "diagonal": Decimal(15)}


def calc_tile(spec: TileSpec, geo: Geometry, surface: str, layout: str, waste: Decimal | None):
    """Повертає (pieces, packs, area, module, waste_factor)."""
    k = DEFAULT_WASTE[layout] if waste is None else waste
    area = geo.wall_area if surface == "walls" else geo.floor_area
    module = (Decimal(spec.length_mm + spec.joint_mm) * Decimal(spec.width_mm + spec.joint_mm)) / Decimal(10**6)
    factor = 1 + k / 100
    pieces = ceil_div(area * factor, module)
    packs = ceil_div(Decimal(pieces), Decimal(spec.pcs_per_box))
    return pieces, packs, area, module, factor
