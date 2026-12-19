from decimal import Decimal as D

import pytest

from repaircalc.core.errors import DomainError
from repaircalc.core.geometry import compute_geometry
from repaircalc.core.models import Opening, Room


def test_control_geometry(room):
    g = compute_geometry(room)
    assert g.floor_area == D("12")
    assert g.perimeter == D("14")
    assert g.wall_area == D("33.95")
    assert g.door_width == D("0.9")


def test_without_openings(bare_room):
    g = compute_geometry(bare_room)
    assert g.wall_area == D("37.8")
    assert g.door_width == 0


def test_window_does_not_count_as_door():
    room = Room(D(4), D(3), D("2.7"), (Opening("window", D("1.4"), D("1.4")),))
    assert compute_geometry(room).door_width == 0


def test_opening_taller_than_ceiling():
    room = Room(D(4), D(3), D("2.5"), (Opening("door", D("0.9"), D("2.6")),))
    with pytest.raises(DomainError) as e:
        compute_geometry(room)
    assert e.value.code == "OPENING_TOO_TALL"
    assert e.value.field == "room.openings[0].height_m"
    assert e.value.status == 422


def test_openings_cover_all_walls():
    room = Room(D("0.5"), D("0.5"), D(2), (Opening("window", D(5), D(2)),))
    with pytest.raises(DomainError) as e:
        compute_geometry(room)
    assert e.value.code == "OPENINGS_TOO_LARGE"


def test_doors_wider_than_perimeter():
    room = Room(D("0.5"), D("0.5"), D(2), (Opening("door", D(3), D("0.3")),))
    with pytest.raises(DomainError) as e:
        compute_geometry(room)
    assert e.value.code == "OPENINGS_TOO_LARGE"
    assert "дверей" in e.value.message


def test_error_to_dict():
    err = DomainError("X", "текст", "поле")
    assert err.to_dict() == {"error": {"code": "X", "field": "поле", "message": "текст"}}
