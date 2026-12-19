"""Шпалери: смуги, вихід смуг із рулону, кількість рулонів."""
from decimal import Decimal

from .errors import DomainError
from .models import Geometry, WallpaperSpec
from .numeric import ceil_div, floor_div


def calc_wallpaper(spec: WallpaperSpec, geo: Geometry, room_height: Decimal):
    """Повертає (strips, per_roll, rolls, strip_len, roll_len, roll_width)."""
    roll_width = Decimal(spec.roll_width_mm) / 1000
    roll_len = Decimal(spec.roll_length_mm) / 1000
    repeat = Decimal(spec.repeat_mm) / 1000
    trim = Decimal(spec.trim_mm) / 1000

    need = room_height + trim
    strip_len = ceil_div(need, repeat) * repeat if repeat > 0 else need

    per_roll = floor_div(roll_len, strip_len)
    if per_roll < 1:
        raise DomainError(
            "STRIP_LONGER_THAN_ROLL",
            "Довжина смуги шпалер більша за довжину рулону; перевірте висоту стелі й рулон",
            "items.wallpaper",
        )
    strips = ceil_div(geo.perimeter - geo.door_width, roll_width)
    rolls = ceil_div(Decimal(strips), Decimal(per_roll))
    return strips, per_roll, rolls, strip_len, roll_len, roll_width
