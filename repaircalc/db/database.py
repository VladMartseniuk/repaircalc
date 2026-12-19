"""Підключення до SQLite, створення схеми та початкове наповнення довідника."""
import os
import sqlite3
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")

# Початкові матеріали контрольного прикладу (ціни умовні): id 1-4.
SEED = [
    ("tile", "Плитка 300×300, 11 шт. у коробці", 85000, "tile_specs",
     {"length_mm": 300, "width_mm": 300, "joint_mm": 3, "pcs_per_box": 11}),
    ("paint", "Фарба інтер'єрна 2,5 л", 62000, "paint_specs",
     {"coverage_ml_m2": 100, "can_volume_ml": 2500}),
    ("wallpaper", "Шпалери 0,53×10,05 м", 54000, "wallpaper_specs",
     {"roll_width_mm": 530, "roll_length_mm": 10050, "repeat_mm": 0, "trim_mm": 100}),
    ("laminate", "Ламінат, упаковка 2,4 м²", 115000, "laminate_specs",
     {"pack_area_cm2": 24000}),
]


def default_db_path() -> str:
    return os.environ.get("REPAIRCALC_DB", "repaircalc.db")


def connect(path: str | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(path or default_db_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn: sqlite3.Connection, seed: bool = True) -> None:
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    if seed and conn.execute("SELECT COUNT(*) FROM materials").fetchone()[0] == 0:
        for kind, name, price, table, spec in SEED:
            cur = conn.execute("INSERT INTO materials(kind, name, price_kop) VALUES (?, ?, ?)", (kind, name, price))
            cols = ", ".join(["material_id", *spec])
            marks = ", ".join("?" * (len(spec) + 1))
            conn.execute(f"INSERT INTO {table}({cols}) VALUES ({marks})", (cur.lastrowid, *spec.values()))
    conn.commit()
