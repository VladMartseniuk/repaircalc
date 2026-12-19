import pytest

NEW = {
    "tile": {"kind": "tile", "name": "Плитка 600×600", "price_kop": 120000,
             "spec": {"length_mm": 600, "width_mm": 600, "joint_mm": 2, "pcs_per_box": 4}},
    "paint": {"kind": "paint", "name": "Фарба 5 л", "spec": {"coverage_ml_m2": 120, "can_volume_ml": 5000}},
    "wallpaper": {"kind": "wallpaper", "name": "Шпалери 1,06×10 м", "price_kop": 70000,
                  "spec": {"roll_width_mm": 1060, "roll_length_mm": 10000, "repeat_mm": 640, "trim_mm": 100}},
    "laminate": {"kind": "laminate", "name": "Ламінат 1,9 м²", "price_kop": 90000, "spec": {"pack_area_cm2": 19000}},
}


def test_seed_catalogue(client):
    items = client.get("/api/materials").json()
    assert [m["kind"] for m in items] == ["tile", "paint", "wallpaper", "laminate"]
    assert items[0]["spec"] == {"length_mm": 300, "width_mm": 300, "joint_mm": 3, "pcs_per_box": 11}


def test_filter_by_kind(client):
    items = client.get("/api/materials", params={"kind": "paint"}).json()
    assert len(items) == 1 and items[0]["id"] == 2


def test_invalid_kind_filter(client):
    r = client.get("/api/materials", params={"kind": "parquet"})
    assert r.status_code == 422 and r.json()["error"]["field"] == "kind"


def test_get_one_and_404(client):
    assert client.get("/api/materials/3").json()["kind"] == "wallpaper"
    r = client.get("/api/materials/999")
    assert r.status_code == 404 and r.json()["error"]["code"] == "UNKNOWN_MATERIAL"


def test_id_must_be_number(client):
    r = client.get("/api/materials/abc")
    assert r.status_code == 422 and "має бути числом" in r.json()["error"]["message"]


@pytest.mark.parametrize("kind", list(NEW))
def test_add_material_of_each_kind(client, kind):
    r = client.post("/api/materials", json=NEW[kind])
    assert r.status_code == 201
    body = r.json()
    assert body["id"] == 5 and body["kind"] == kind and body["spec"] == NEW[kind]["spec"]
    assert client.get("/api/materials/5").json()["name"] == NEW[kind]["name"]


def test_new_material_can_be_used_in_calculation(client, req):
    mid = client.post("/api/materials", json=NEW["tile"]).json()["id"]
    req["items"] = [{"kind": "tile", "material_id": mid, "waste_percent": "10"}]
    item = client.post("/api/calculate", json=req).json()["items"][0]
    assert item["quantity"] == {"pieces": 37, "packs": 10}


def test_add_invalid_material(client):
    bad = dict(NEW["tile"], spec={"length_mm": 300})
    assert client.post("/api/materials", json=bad).status_code == 422
    bad = dict(NEW["tile"], name="")
    assert client.post("/api/materials", json=bad).status_code == 422
    bad = dict(NEW["tile"], kind="parquet")
    assert client.post("/api/materials", json=bad).status_code == 422


def test_duplicate_name_is_rejected(client):
    client.post("/api/materials", json=NEW["tile"])
    r = client.post("/api/materials", json=NEW["tile"])
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION_ERROR"


def test_patch_price(client):
    r = client.patch("/api/materials/1", json={"price_kop": 99900})
    assert r.status_code == 200 and r.json()["price_kop"] == 99900
    assert client.patch("/api/materials/1", json={"price_kop": None}).json()["price_kop"] is None


def test_patch_price_errors(client):
    assert client.patch("/api/materials/999", json={"price_kop": 1}).status_code == 404
    r = client.patch("/api/materials/1", json={"price_kop": -5})
    assert r.status_code == 422 and "Ціна" in r.json()["error"]["message"]
