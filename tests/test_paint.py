from decimal import Decimal as D

from repaircalc.core.geometry import compute_geometry
from repaircalc.core.paint import calc_paint


def test_control_paint(paint_spec, room):
    liters, cans, q, factor, can_l = calc_paint(paint_spec, compute_geometry(room), 2, D(10))
    assert liters == D("7.469")
    assert cans == 3
    assert (q, can_l) == (D("0.1"), D("2.5"))


def test_three_layers(paint_spec, room):
    liters, cans, *_ = calc_paint(paint_spec, compute_geometry(room), 3, D(10))
    assert liters == D("11.2035")
    assert cans == 5


def test_ignoring_openings(paint_spec, bare_room):
    liters, cans, *_ = calc_paint(paint_spec, compute_geometry(bare_room), 2, D(10))
    assert liters == D("8.316")
    assert cans == 4


def test_default_waste_is_ten_percent(paint_spec, room):
    geo = compute_geometry(room)
    assert calc_paint(paint_spec, geo, 2, None)[0] == calc_paint(paint_spec, geo, 2, D(10))[0]
