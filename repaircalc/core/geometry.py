"""Площі кімнати та перевірка узгодженості отворів зі стінами."""
from decimal import Decimal

from .errors import DomainError
from .models import Geometry, Room


def compute_geometry(room: Room) -> Geometry:
    floor_area = room.length * room.width
    perimeter = 2 * (room.length + room.width)
    gross_walls = perimeter * room.height

    openings_area = Decimal(0)
    door_width = Decimal(0)
    for i, o in enumerate(room.openings):
        if o.height > room.height:
            raise DomainError(
                "OPENING_TOO_TALL",
                f"Отвір №{i + 1} вищий за стелю",
                f"room.openings[{i}].height_m",
            )
        openings_area += o.width * o.height
        if o.kind == "door":
            door_width += o.width

    if openings_area >= gross_walls:
        raise DomainError(
            "OPENINGS_TOO_LARGE",
            "Сума площ отворів не менша за площу стін",
            "room.openings",
        )
    if door_width >= perimeter:
        raise DomainError(
            "OPENINGS_TOO_LARGE",
            "Сума ширин дверей не менша за периметр кімнати",
            "room.openings",
        )
    return Geometry(floor_area, perimeter, gross_walls - openings_area, door_width)
