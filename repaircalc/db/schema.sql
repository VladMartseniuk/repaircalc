-- Схема бази даних RepairCalc (рис. 5 у ЛР4). Усі розміри й ціни - цілі числа.
CREATE TABLE IF NOT EXISTS materials (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    kind       TEXT NOT NULL CHECK (kind IN ('tile', 'paint', 'wallpaper', 'laminate')),
    name       TEXT NOT NULL,
    price_kop  INTEGER CHECK (price_kop IS NULL OR price_kop >= 0),
    UNIQUE (kind, name)
);

CREATE TABLE IF NOT EXISTS tile_specs (
    material_id INTEGER PRIMARY KEY REFERENCES materials(id) ON DELETE CASCADE,
    length_mm   INTEGER NOT NULL,
    width_mm    INTEGER NOT NULL,
    joint_mm    INTEGER NOT NULL,
    pcs_per_box INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS paint_specs (
    material_id    INTEGER PRIMARY KEY REFERENCES materials(id) ON DELETE CASCADE,
    coverage_ml_m2 INTEGER NOT NULL,
    can_volume_ml  INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS wallpaper_specs (
    material_id    INTEGER PRIMARY KEY REFERENCES materials(id) ON DELETE CASCADE,
    roll_width_mm  INTEGER NOT NULL,
    roll_length_mm INTEGER NOT NULL,
    repeat_mm      INTEGER NOT NULL,
    trim_mm        INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS laminate_specs (
    material_id   INTEGER PRIMARY KEY REFERENCES materials(id) ON DELETE CASCADE,
    pack_area_cm2 INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS calculations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at  TEXT NOT NULL,
    input_json  TEXT NOT NULL,
    result_json TEXT NOT NULL,
    total_kop   INTEGER
);
