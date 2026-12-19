import sqlite3

import pytest

from repaircalc.api.handlers import build_path, message_for
from repaircalc.core.errors import DomainError
from repaircalc.db import database, repository


@pytest.fixture
def conn(tmp_path):
    c = database.connect(str(tmp_path / "r.db"))
    database.init_db(c)
    yield c
    c.close()


def test_init_is_idempotent(conn):
    database.init_db(conn)
    assert conn.execute("SELECT COUNT(*) FROM materials").fetchone()[0] == 4


def test_init_without_seed(tmp_path):
    c = database.connect(str(tmp_path / "empty.db"))
    database.init_db(c, seed=False)
    assert repository.list_materials(c) == []
    c.close()


def test_default_db_path_from_environment(monkeypatch):
    monkeypatch.setenv("REPAIRCALC_DB", "custom.db")
    assert database.default_db_path() == "custom.db"
    monkeypatch.delenv("REPAIRCALC_DB")
    assert database.default_db_path() == "repaircalc.db"


def test_foreign_keys_are_enabled(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO tile_specs VALUES (999, 1, 1, 1, 1)")


def test_price_cannot_be_negative(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("UPDATE materials SET price_kop = -1 WHERE id = 1")


def test_database_error_becomes_domain_error(conn):
    conn.close()
    with pytest.raises(DomainError) as e:
        repository.get_material(conn, 1)
    assert e.value.code == "DATABASE_ERROR" and e.value.status == 500


def test_repository_returns_none_for_missing(conn):
    assert repository.get_material(conn, 999) is None
    assert repository.update_price(conn, 999, 1) is None
    assert repository.get_calculation(conn, 999) is None


def test_calculation_roundtrip(conn):
    cid = repository.save_calculation(conn, {"a": "б"}, {"total_kop": 5})
    got = repository.get_calculation(conn, cid)
    assert got["input"] == {"a": "б"} and got["total_kop"] == 5
    assert repository.list_calculations(conn)[0]["id"] == cid


def test_build_path_variants():
    assert build_path(("body", "items", 0, "tile", "layout")) == "items[0].layout"
    assert build_path(("body", "room", "openings", 1, "width_m")) == "room.openings[1].width_m"
    assert build_path(("query", "kind")) == "kind"
    assert build_path(("body", 0)) == "[0]"
    assert build_path(("body", "items", 2, "spec", "length_mm")) == "items[2].spec.length_mm"


def test_message_fallbacks():
    assert "поза допустимим діапазоном" in message_for({"type": "greater_than", "input": 1}, "zzz")
    assert message_for({"type": "string_type", "msg": "Input should be a valid string"}, "name") == \
        "Input should be a valid string"
