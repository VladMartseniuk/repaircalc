import pytest


def test_control_example(client, req):
    r = client.post("/api/calculate", json=req)
    assert r.status_code == 200
    body = r.json()
    assert body["room"] == {"floor_area_m2": "12.00", "perimeter_m": "14.00", "wall_area_m2": "33.95"}
    qty = {i["kind"]: i["quantity"] for i in body["items"]}
    assert qty["tile"] == {"pieces": 144, "packs": 14}
    assert qty["paint"] == {"liters": "7.469", "packs": 3}
    assert qty["wallpaper"] == {"strips": 25, "strips_per_roll": 3, "packs": 9}
    assert qty["laminate"] == {"area_m2": "12.84", "packs": 6}
    assert [i["cost_kop"] for i in body["items"]] == [1190000, 186000, 486000, 690000]
    assert body["total_kop"] == 2552000 and body["prices_complete"] is True


def test_numbers_are_accepted_instead_of_strings(client, req):
    req["room"]["length_m"] = 4.0
    req["room"]["height_m"] = 2.7
    assert client.post("/api/calculate", json=req).status_code == 200


def test_defaults_for_optional_fields(client, req):
    req["items"] = [{"kind": "tile", "material_id": 1}, {"kind": "laminate", "material_id": 4}]
    body = client.post("/api/calculate", json=req).json()
    assert body["items"][0]["quantity"]["pieces"] == 144  # пряме укладання, запас 10 %
    assert body["items"][1]["quantity"]["area_m2"] == "12.84"  # запас 7 %


def test_tile_on_walls(client, req):
    req["items"] = [{"kind": "tile", "material_id": 1, "surface": "walls"}]
    assert client.post("/api/calculate", json=req).json()["items"][0]["quantity"]["pieces"] == 407


def test_custom_spec_without_catalogue(client, req):
    req["items"] = [{"kind": "tile", "spec": {"length_mm": 600, "width_mm": 600, "joint_mm": 3, "pcs_per_box": 4},
                     "waste_percent": "10"}]
    body = client.post("/api/calculate", json=req).json()
    assert body["items"][0]["quantity"] == {"pieces": 37, "packs": 10}
    assert body["items"][0]["cost_kop"] is None and body["prices_complete"] is False
    assert body["items"][0]["material_id"] is None


def test_spec_overrides_catalogue_and_price_override(client, req):
    req["items"] = [{"kind": "tile", "material_id": 1, "spec": {"joint_mm": 0}, "price_kop": 1000}]
    item = client.post("/api/calculate", json=req).json()["items"][0]
    assert item["quantity"]["pieces"] == 147 and item["cost_kop"] == 14 * 1000


def test_unknown_material(client, req):
    req["items"] = [{"kind": "tile", "material_id": 999}]
    r = client.post("/api/calculate", json=req)
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "UNKNOWN_MATERIAL"
    assert r.json()["error"]["field"] == "items[0].material_id"


def test_material_of_other_kind(client, req):
    req["items"] = [{"kind": "paint", "material_id": 1}]
    assert client.post("/api/calculate", json=req).json()["error"]["code"] == "UNKNOWN_MATERIAL"


def err(client, req):
    r = client.post("/api/calculate", json=req)
    return r.status_code, r.json()["error"]


# --- таблиця 5 з ЛР2: обробка некоректних даних ---------------------------------
@pytest.mark.parametrize("field,value,fragment", [
    ("length_m", "0.4", "Довжина кімнати має бути в межах 0,5 … 50 м, отримано 0,4"),
    ("length_m", "50.1", "50"),
    ("width_m", "0", "Ширина кімнати"),
    ("height_m", "9.5", "Висота стелі має бути в межах 2,0 … 6,0 м, отримано 9,5"),
    ("height_m", "1.9", "Висота стелі"),
])
def test_room_out_of_range(client, req, field, value, fragment):
    req["room"][field] = value
    status, e = err(client, req)
    assert status == 422 and e["code"] == "VALIDATION_ERROR"
    assert e["field"] == f"room.{field}"
    assert fragment in e["message"]


@pytest.mark.parametrize("field,value", [("length_m", "0.5"), ("length_m", "50"), ("height_m", "2.0"), ("height_m", "6.0")])
def test_room_boundaries_are_accepted(client, req, field, value):
    req["room"][field] = value
    req["room"]["openings"] = []
    req["items"] = [{"kind": "laminate", "material_id": 4}]
    assert client.post("/api/calculate", json=req).status_code == 200


def test_opening_out_of_range(client, req):
    req["room"]["openings"][0]["width_m"] = "5.5"
    status, e = err(client, req)
    assert status == 422 and e["field"] == "room.openings[0].width_m"
    assert "Ширина отвору" in e["message"]


def test_missing_field(client, req):
    del req["room"]["width_m"]
    status, e = err(client, req)
    assert status == 422 and e["field"] == "room.width_m" and "обов'язкове" in e["message"]


def test_not_a_number(client, req):
    req["room"]["length_m"] = "abc"
    assert "має бути числом" in err(client, req)[1]["message"]


def test_unknown_kind(client, req):
    req["items"] = [{"kind": "parquet", "material_id": 1}]
    status, e = err(client, req)
    assert status == 422 and "Невідомий або відсутній тип матеріалу" in e["message"]


def test_missing_kind(client, req):
    req["items"] = [{"material_id": 1}]
    assert "тип матеріалу" in err(client, req)[1]["message"]


def test_unknown_layout_and_surface(client, req):
    req["items"] = [{"kind": "tile", "material_id": 1, "layout": "herringbone"}]
    status, e = err(client, req)
    assert e["field"] == "items[0].layout" and "Недопустиме значення" in e["message"]
    req["items"] = [{"kind": "tile", "material_id": 1, "surface": "ceiling"}]
    assert err(client, req)[1]["field"] == "items[0].surface"


def test_zero_size_in_spec(client, req):
    req["items"] = [{"kind": "tile", "spec": {"length_mm": 0, "width_mm": 300, "joint_mm": 3, "pcs_per_box": 11}}]
    status, e = err(client, req)
    assert e["field"] == "items[0].spec.length_mm" and "Довжина плитки" in e["message"]


def test_layers_and_waste_range(client, req):
    req["items"] = [{"kind": "paint", "material_id": 2, "layers": 5}]
    assert "Кількість шарів" in err(client, req)[1]["message"]
    req["items"] = [{"kind": "paint", "material_id": 2, "waste_percent": "51"}]
    assert "Запас матеріалу" in err(client, req)[1]["message"]


def test_no_items(client, req):
    req["items"] = []
    assert "хоча б одна позиція" in err(client, req)[1]["message"]


def test_too_many_openings(client, req):
    req["room"]["openings"] = [{"kind": "window", "width_m": "0.5", "height_m": "0.5"}] * 21
    assert "не більше 20" in err(client, req)[1]["message"]


def test_unknown_field_is_rejected(client, req):
    req["room"]["colour"] = "white"
    assert "Невідоме поле" in err(client, req)[1]["message"]


def test_item_without_material_and_spec(client, req):
    req["items"] = [{"kind": "paint"}]
    assert "material_id або spec" in err(client, req)[1]["message"]


def test_incomplete_spec_without_material(client, req):
    req["items"] = [{"kind": "tile", "spec": {"length_mm": 300}}]
    status, e = err(client, req)
    assert status == 422 and e["field"] == "items[0].spec" and "width_mm" in e["message"]


def test_malformed_json(client):
    r = client.post("/api/calculate", content=b"{bad", headers={"Content-Type": "application/json"})
    assert r.status_code == 422
    assert r.json()["error"]["message"] == "Некоректний JSON у тілі запиту"
    assert r.json()["error"]["field"] is None


# --- геометричні й доменні помилки ----------------------------------------------
def test_openings_too_large(client, req):
    req["room"] = {"length_m": "0.5", "width_m": "0.5", "height_m": "2.0",
                   "openings": [{"kind": "window", "width_m": "5.0", "height_m": "2.0"}]}
    req["items"] = [{"kind": "laminate", "material_id": 4}]
    status, e = err(client, req)
    assert status == 422 and e["code"] == "OPENINGS_TOO_LARGE"


def test_opening_too_tall(client, req):
    req["room"]["height_m"] = "2.0"
    status, e = err(client, req)
    assert e["code"] == "OPENING_TOO_TALL" and e["field"] == "room.openings[0].height_m"


def test_strip_longer_than_roll(client, req):
    req["room"]["height_m"] = "5.0"
    req["room"]["openings"] = []
    req["items"] = [{"kind": "wallpaper", "material_id": 3, "spec": {"roll_length_mm": 5000}}]
    status, e = err(client, req)
    assert status == 422 and e["code"] == "STRIP_LONGER_THAN_ROLL"
