"""Фарба: об'єм за шарами й витратою та кількість банок."""
from decimal import Decimal

from .numeric import ceil_div
from .models import Geometry, PaintSpec

DEFAULT_WASTE = Decimal(10)


def calc_paint(spec: PaintSpec, geo: Geometry, layers: int, waste: Decimal | None):
    """Повертає (liters, cans, q, factor, can_volume_l)."""
    k = DEFAULT_WASTE if waste is None else waste
    q = Decimal(spec.coverage_ml_m2) / 1000  # л/м²
    factor = 1 + k / 100
    liters = geo.wall_area * layers * q * factor
    can_l = Decimal(spec.can_volume_ml) / 1000
    return liters, ceil_div(liters, can_l), q, factor, can_l
