from decimal import Decimal as D

import pytest

from repaircalc.core import explain, pricing
from repaircalc.core.geometry import compute_geometry
from repaircalc.core.laminate import calc_laminate
from repaircalc.core.models import LaminateSpec, Opening, Room


def test_control_laminate(laminate_spec, room):
    area, packs, factor, pack_area = calc_laminate(laminate_spec, compute_geometry(room), "straight", D(7))
    assert (area, packs) == (D("12.84"), 6)
    assert pack_area == D("2.4")


def test_default_waste_by_layout(laminate_spec, room):
    geo = compute_geometry(room)
    assert calc_laminate(laminate_spec, geo, "straight", None)[0] == D("12.84")
    assert calc_laminate(laminate_spec, geo, "diagonal", None)[0] == D("13.8")


def test_exact_value_not_rounded_up_by_float_error():
    """12 м² · 1,10 / 1,2 м² рівно 11 упаковок; у float вийшло б 12 (11,000000000000002)."""
    room = Room(D(4), D(3), D("2.7"))
    _, packs, _, _ = calc_laminate(LaminateSpec(12000), compute_geometry(room), "straight", D(10))
    assert packs == 11
    import math
    assert math.ceil(12 * (1 + 0.1) / 1.2) == 12


def test_item_cost():
    assert pricing.item_cost(3, 62000) == 186000
    assert pricing.item_cost(3, None) is None
    assert pricing.item_cost(0, 100) == 0


def test_total_cost():
    assert pricing.total_cost([100, 200]) == (300, True)
    assert pricing.total_cost([100, None]) == (100, False)
    assert pricing.total_cost([]) == (0, True)


@pytest.mark.parametrize("n,word", [(1, "банка"), (2, "банки"), (4, "банки"), (5, "банок"),
                                    (11, "банок"), (12, "банок"), (21, "банка"), (22, "банки"), (100, "банок")])
def test_plural(n, word):
    assert explain.plural(n, "банка", "банки", "банок") == word


def test_formatting():
    assert explain.fmt(D("0.091809"), 4) == "0,0918"
    assert explain.fmt(D("2.675"), 2) == "2,68"  # округлення half-up
    assert explain.fmt(D(12), 2) == "12,00"
    assert explain.fmt_t(D("7.4690"), 3) == "7,469"
    assert explain.fmt_t(D("12.00"), 2) == "12"
    assert explain.fmt_t(D("2.50"), 3) == "2,5"
    assert explain.fmt_t(D(5), 0) == "5"


def test_explanations_contain_numbers():
    assert "144 шт." in explain.explain_tile(D(12), D("1.1"), D("0.091809"), 144, 11, 14)
    assert explain.explain_paint(D("33.95"), 2, D("0.1"), D("1.1"), D("7.469"), D("2.5"), 3).endswith("3 банки")
    assert "R = ⌈25 / 3⌉ = 9" in explain.explain_wallpaper(D("13.1"), D("0.53"), 25, D("10.05"), D("2.8"), 3, 9)
    assert explain.explain_laminate(D(12), D("1.07"), D("12.84"), D("2.4"), 6).endswith("6 упаковок")
