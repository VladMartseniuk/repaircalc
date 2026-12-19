from decimal import Decimal as D

from repaircalc.core.models import TileSpec
from repaircalc.core.tile import calc_tile


def test_control_tile(tile_spec, room):
    from repaircalc.core.geometry import compute_geometry
    pieces, packs, area, module, factor = calc_tile(tile_spec, compute_geometry(room), "floor", "straight", D(10))
    assert (pieces, packs) == (144, 14)
    assert module == D("0.091809")
    assert area == D(12)
    assert factor == D("1.1")


def test_default_waste_straight_and_diagonal(tile_spec, room):
    from repaircalc.core.geometry import compute_geometry
    geo = compute_geometry(room)
    assert calc_tile(tile_spec, geo, "floor", "straight", None)[0] == 144
    assert calc_tile(tile_spec, geo, "floor", "diagonal", None)[:2] == (151, 14)


def test_zero_joint(room):
    from repaircalc.core.geometry import compute_geometry
    r = calc_tile(TileSpec(300, 300, 0, 11), compute_geometry(room), "floor", "straight", D(10))
    assert r[:2] == (147, 14)


def test_large_tile(room):
    from repaircalc.core.geometry import compute_geometry
    r = calc_tile(TileSpec(600, 600, 3, 4), compute_geometry(room), "floor", "straight", D(10))
    assert r[:2] == (37, 10)


def test_tile_on_walls_uses_wall_area(tile_spec, room):
    from repaircalc.core.geometry import compute_geometry
    geo = compute_geometry(room)
    pieces, _, area, _, _ = calc_tile(tile_spec, geo, "walls", "straight", D(10))
    assert area == geo.wall_area
    assert pieces == 407  # 33,95 · 1,1 / 0,091809 = 406,8


def test_exact_division_does_not_add_extra_piece(room):
    from repaircalc.core.geometry import compute_geometry
    r = calc_tile(TileSpec(1000, 1000, 0, 4), compute_geometry(room), "floor", "straight", D(0))
    assert r[:2] == (12, 3)
