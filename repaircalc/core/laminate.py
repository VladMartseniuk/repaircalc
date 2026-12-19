"""Ламінат: площа із запасом і кількість упаковок."""
from decimal import Decimal

from .numeric import ceil_div
from .models import Geometry, LaminateSpec

DEFAULT_WASTE = {"straight": Decimal(7), "diagonal": Decimal(15)}


def calc_laminate(spec: LaminateSpec, geo: Geometry, layout: str, waste: Decimal | None):
    """Повертає (area_with_waste, packs, factor, pack_area_m2)."""
    k = DEFAULT_WASTE[layout] if waste is None else waste
    factor = 1 + k / 100
    area = geo.floor_area * factor
    pack_area = Decimal(spec.pack_area_cm2) / 10000
    return area, ceil_div(area, pack_area), factor, pack_area
