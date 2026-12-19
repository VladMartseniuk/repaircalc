"""Єдине місце доступу до SQLite: жодної логіки розрахунку."""
import functools
import json
import sqlite3
from datetime import datetime, timezone

from ..core.errors import DomainError

SPEC_TABLES = {
    "tile": ("tile_specs", ("length_mm", "width_mm", "joint_mm", "pcs_per_box")),
    "paint": ("paint_specs", ("coverage_ml_m2", "can_volume_ml")),
    "wallpaper": ("wallpaper_specs", ("roll_width_mm", "roll_length_mm", "repeat_mm", "trim_mm")),
    "laminate": ("laminate_specs", ("pack_area_cm2",)),
}


def _guard(func):
    """Помилки SQLite перетворюються на DomainError(DATABASE_ERROR)."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except sqlite3.IntegrityError as exc:
            raise DomainError("VALIDATION_ERROR", f"Порушено обмеження бази даних: {exc}", "name") from exc
        except sqlite3.Error as exc:
            raise DomainError("DATABASE_ERROR", "Помилка доступу до бази даних", None, status=500) from exc

    return wrapper


def _material_row(conn, row) -> dict:
    table, cols = SPEC_TABLES[row["kind"]]
    spec = conn.execute(f"SELECT {', '.join(cols)} FROM {table} WHERE material_id = ?", (row["id"],)).fetchone()
    return {"id": row["id"], "kind": row["kind"], "name": row["name"],
            "price_kop": row["price_kop"], "spec": dict(spec)}


@_guard
def get_material(conn, material_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM materials WHERE id = ?", (material_id,)).fetchone()
    return None if row is None else _material_row(conn, row)


@_guard
def list_materials(conn, kind: str | None = None) -> list[dict]:
    if kind is None:
        rows = conn.execute("SELECT * FROM materials ORDER BY id").fetchall()
    else:
        rows = conn.execute("SELECT * FROM materials WHERE kind = ? ORDER BY id", (kind,)).fetchall()
    return [_material_row(conn, r) for r in rows]


@_guard
def add_material(conn, kind: str, name: str, price_kop: int | None, spec: dict) -> dict:
    table, cols = SPEC_TABLES[kind]
    cur = conn.execute("INSERT INTO materials(kind, name, price_kop) VALUES (?, ?, ?)", (kind, name, price_kop))
    conn.execute(
        f"INSERT INTO {table}(material_id, {', '.join(cols)}) VALUES ({', '.join('?' * (len(cols) + 1))})",
        (cur.lastrowid, *[spec[c] for c in cols]),
    )
    conn.commit()
    return get_material(conn, cur.lastrowid)


@_guard
def update_price(conn, material_id: int, price_kop: int | None) -> dict | None:
    cur = conn.execute("UPDATE materials SET price_kop = ? WHERE id = ?", (price_kop, material_id))
    conn.commit()
    return None if cur.rowcount == 0 else get_material(conn, material_id)


@_guard
def save_calculation(conn, input_data: dict, result: dict) -> int:
    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cur = conn.execute(
        "INSERT INTO calculations(created_at, input_json, result_json, total_kop) VALUES (?, ?, ?, ?)",
        (created, json.dumps(input_data, ensure_ascii=False), json.dumps(result, ensure_ascii=False), result.get("total_kop")),
    )
    conn.commit()
    return cur.lastrowid


@_guard
def get_calculation(conn, calc_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM calculations WHERE id = ?", (calc_id,)).fetchone()
    if row is None:
        return None
    return {"id": row["id"], "created_at": row["created_at"], "total_kop": row["total_kop"],
            "input": json.loads(row["input_json"]), "result": json.loads(row["result_json"])}


@_guard
def list_calculations(conn) -> list[dict]:
    rows = conn.execute("SELECT id, created_at, total_kop FROM calculations ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]
