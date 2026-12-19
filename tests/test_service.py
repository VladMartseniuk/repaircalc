from decimal import Decimal as D

from repaircalc.core.models import Item, Room
from repaircalc.core.service import calculate_room


def test_control_example(room, control_items):
    res = calculate_room(room, control_items)
    by_kind = {r.kind: r for r in res.items}
    assert (res.geometry.floor_area, res.geometry.wall_area) == (D(12), D("33.95"))
    assert by_kind["tile"].quantity == {"pieces": 144, "packs": 14}
    assert by_kind["paint"].quantity == {"liters": "7.469", "packs": 3}
    assert by_kind["wallpaper"].quantity == {"strips": 25, "strips_per_roll": 3, "packs": 9}
    assert by_kind["laminate"].quantity == {"area_m2": "12.84", "packs": 6}
    assert [r.cost_kop for r in res.items] == [1190000, 186000, 486000, 690000]
    assert res.total_kop == 2552000
    assert res.prices_complete is True


def test_explanations_of_control_example(room, control_items):
    texts = [r.explanation for r in calculate_room(room, control_items).items]
    assert texts[0] == "N = ⌈12,00·1,10 / 0,0918⌉ = 144 шт.; ⌈144 / 11⌉ = 14 кор."
    assert texts[1] == "V = 33,95·2·0,1·1,10 = 7,469 л; ⌈7,469 / 2,5⌉ = 3 банки"
    assert texts[2] == "n = ⌈13,1 / 0,53⌉ = 25; m = ⌊10,05 / 2,8⌋ = 3; R = ⌈25 / 3⌉ = 9"
    assert texts[3] == "S = 12·1,07 = 12,84 м²; ⌈12,84 / 2,4⌉ = 6 упаковок"


def test_missing_price_gives_null_cost(room, tile_spec, paint_spec):
    items = [Item("tile", tile_spec, None), Item("paint", paint_spec, 62000)]
    res = calculate_room(room, items)
    assert res.items[0].cost_kop is None
    assert res.total_kop == 186000
    assert res.prices_complete is False


def test_empty_items_list(room):
    res = calculate_room(room, [])
    assert res.items == [] and res.total_kop == 0 and res.prices_complete is True


def test_deterministic(room, control_items):
    assert calculate_room(room, control_items) == calculate_room(room, control_items)
