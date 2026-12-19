"""Таблиця 4 з ЛР2: вплив зміни параметрів на результат."""
from decimal import Decimal as D

from repaircalc.core.models import Item, Room, WallpaperSpec, TileSpec
from repaircalc.core.service import calculate_room


def run(room, item):
    return calculate_room(room, [item]).items[0]


def test_tile_joint_removed(room):
    r = run(room, Item("tile", TileSpec(300, 300, 0, 11), waste_percent=D(10)))
    assert r.quantity == {"pieces": 147, "packs": 14}


def test_tile_diagonal_layout(room, tile_spec):
    r = run(room, Item("tile", tile_spec, layout="diagonal"))
    assert r.quantity == {"pieces": 151, "packs": 14}


def test_tile_600(room):
    r = run(room, Item("tile", TileSpec(600, 600, 3, 4), waste_percent=D(10)))
    assert r.quantity == {"pieces": 37, "packs": 10}


def test_paint_three_layers(room, paint_spec):
    r = run(room, Item("paint", paint_spec, layers=3, waste_percent=D(10)))
    assert r.quantity == {"liters": "11.204", "packs": 5}  # 11,2035 -> 11,204 (half-up, 3 знаки)


def test_paint_ignoring_openings(bare_room, paint_spec):
    r = run(bare_room, Item("paint", paint_spec, layers=2, waste_percent=D(10)))
    assert r.quantity == {"liters": "8.316", "packs": 4}


def test_wallpaper_taller_ceiling(room, wallpaper_spec):
    tall = Room(room.length, room.width, D("3.4"), room.openings)
    r = run(tall, Item("wallpaper", wallpaper_spec))
    assert r.quantity == {"strips": 25, "strips_per_roll": 2, "packs": 13}


def test_laminate_waste_15(room, laminate_spec):
    r = run(room, Item("laminate", laminate_spec, waste_percent=D(15)))
    assert r.quantity == {"area_m2": "13.80", "packs": 6}
