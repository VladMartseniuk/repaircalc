def test_save_list_and_open(client, req):
    r = client.post("/api/calculations", json=req)
    assert r.status_code == 201
    saved = r.json()
    assert saved["id"] == 1 and saved["total_kop"] == 2552000

    listing = client.get("/api/calculations").json()
    assert len(listing) == 1 and listing[0]["total_kop"] == 2552000

    one = client.get("/api/calculations/1").json()
    assert one["input"]["room"]["height_m"] == "2.7"
    assert one["result"]["items"][0]["quantity"] == {"pieces": 144, "packs": 14}


def test_saved_calculation_does_not_change_after_price_update(client, req):
    client.post("/api/calculations", json=req)
    client.patch("/api/materials/1", json={"price_kop": 1})
    assert client.get("/api/calculations/1").json()["result"]["total_kop"] == 2552000


def test_invalid_calculation_is_not_saved(client, req):
    req["room"]["height_m"] = "9.5"
    assert client.post("/api/calculations", json=req).status_code == 422
    assert client.get("/api/calculations").json() == []


def test_missing_calculation(client):
    r = client.get("/api/calculations/42")
    assert r.status_code == 404 and r.json()["error"]["code"] == "CALCULATION_NOT_FOUND"


def test_index_page_and_docs(client):
    page = client.get("/")
    assert page.status_code == 200 and "RepairCalc" in page.text
    assert client.get("/docs").status_code == 200
    assert "/api/calculate" in client.get("/openapi.json").json()["paths"]
