"""Моделі Pydantic запитів і відповідей з діапазонами з таблиць 1-3 ЛР4."""
from decimal import Decimal
from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator


def dec(lo: str, hi: str):
    return Annotated[Decimal, Field(ge=Decimal(lo), le=Decimal(hi), allow_inf_nan=False)]


def num(lo: int, hi: int):
    return Annotated[int, Field(ge=lo, le=hi)]


# Діапазони для повідомлень: шлях -> (назва, мін, макс, одиниця)
RANGES = {
    "room.length_m": ("Довжина кімнати", "0,5", "50", "м"),
    "room.width_m": ("Ширина кімнати", "0,5", "50", "м"),
    "room.height_m": ("Висота стелі", "2,0", "6,0", "м"),
    "room.openings[].width_m": ("Ширина отвору", "0,3", "5,0", "м"),
    "room.openings[].height_m": ("Висота отвору", "0,3", "3,0", "м"),
}
FIELD_RANGES = {
    "length_mm": ("Довжина плитки", "20", "1200", "мм"),
    "width_mm": ("Ширина плитки", "20", "1200", "мм"),
    "joint_mm": ("Ширина шва", "0", "10", "мм"),
    "pcs_per_box": ("Кількість плиток у коробці", "1", "100", "шт."),
    "coverage_ml_m2": ("Витрата фарби", "50", "500", "мл/м²"),
    "can_volume_ml": ("Об'єм банки", "500", "20 000", "мл"),
    "roll_width_mm": ("Ширина рулону", "400", "1500", "мм"),
    "roll_length_mm": ("Довжина рулону", "5000", "50 000", "мм"),
    "repeat_mm": ("Висота рапорту", "0", "1000", "мм"),
    "trim_mm": ("Припуск на підрізання", "0", "300", "мм"),
    "pack_area_cm2": ("Площа упаковки", "5000", "100 000", "см²"),
    "waste_percent": ("Запас матеріалу", "0", "50", "%"),
    "layers": ("Кількість шарів", "1", "4", ""),
    "price_kop": ("Ціна", "0", "100 000 000", "коп."),
    "material_id": ("Ідентифікатор матеріалу", "1", "—", ""),
}

KINDS = ("tile", "paint", "wallpaper", "laminate")


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


# --- кімната ---------------------------------------------------------------
class OpeningIn(Strict):
    kind: Literal["door", "window"]
    width_m: dec("0.3", "5.0")
    height_m: dec("0.3", "3.0")


class RoomIn(Strict):
    length_m: dec("0.5", "50")
    width_m: dec("0.5", "50")
    height_m: dec("2.0", "6.0")
    openings: list[OpeningIn] = Field(default_factory=list, max_length=20)


# --- характеристики матеріалів ---------------------------------------------
class TileSpecIn(Strict):
    length_mm: num(20, 1200) | None = None
    width_mm: num(20, 1200) | None = None
    joint_mm: num(0, 10) | None = None
    pcs_per_box: num(1, 100) | None = None


class PaintSpecIn(Strict):
    coverage_ml_m2: num(50, 500) | None = None
    can_volume_ml: num(500, 20000) | None = None


class WallpaperSpecIn(Strict):
    roll_width_mm: num(400, 1500) | None = None
    roll_length_mm: num(5000, 50000) | None = None
    repeat_mm: num(0, 1000) | None = None
    trim_mm: num(0, 300) | None = None


class LaminateSpecIn(Strict):
    pack_area_cm2: num(5000, 100000) | None = None


class TileSpecFull(Strict):
    length_mm: num(20, 1200)
    width_mm: num(20, 1200)
    joint_mm: num(0, 10)
    pcs_per_box: num(1, 100)


class PaintSpecFull(Strict):
    coverage_ml_m2: num(50, 500)
    can_volume_ml: num(500, 20000)


class WallpaperSpecFull(Strict):
    roll_width_mm: num(400, 1500)
    roll_length_mm: num(5000, 50000)
    repeat_mm: num(0, 1000)
    trim_mm: num(0, 300)


class LaminateSpecFull(Strict):
    pack_area_cm2: num(5000, 100000)


# --- позиції розрахунку ----------------------------------------------------
class ItemBase(Strict):
    material_id: int | None = Field(default=None, ge=1)
    price_kop: num(0, 100_000_000) | None = None

    @model_validator(mode="after")
    def _need_source(self):
        if self.material_id is None and getattr(self, "spec", None) is None:
            raise ValueError("Потрібно вказати material_id або spec")
        return self


class TileItem(ItemBase):
    kind: Literal["tile"]
    spec: TileSpecIn | None = None
    surface: Literal["floor", "walls"] = "floor"
    layout: Literal["straight", "diagonal"] = "straight"
    waste_percent: dec("0", "50") | None = None


class PaintItem(ItemBase):
    kind: Literal["paint"]
    spec: PaintSpecIn | None = None
    layers: num(1, 4) = 2
    waste_percent: dec("0", "50") | None = None


class WallpaperItem(ItemBase):
    kind: Literal["wallpaper"]
    spec: WallpaperSpecIn | None = None


class LaminateItem(ItemBase):
    kind: Literal["laminate"]
    spec: LaminateSpecIn | None = None
    layout: Literal["straight", "diagonal"] = "straight"
    waste_percent: dec("0", "50") | None = None


Item = Annotated[Union[TileItem, PaintItem, WallpaperItem, LaminateItem], Field(discriminator="kind")]


class CalcRequest(Strict):
    room: RoomIn
    items: list[Item] = Field(min_length=1, max_length=20)


# --- довідник ----------------------------------------------------------------
class TileMaterial(Strict):
    kind: Literal["tile"]
    name: str = Field(min_length=1, max_length=100)
    price_kop: num(0, 100_000_000) | None = None
    spec: TileSpecFull


class PaintMaterial(Strict):
    kind: Literal["paint"]
    name: str = Field(min_length=1, max_length=100)
    price_kop: num(0, 100_000_000) | None = None
    spec: PaintSpecFull


class WallpaperMaterial(Strict):
    kind: Literal["wallpaper"]
    name: str = Field(min_length=1, max_length=100)
    price_kop: num(0, 100_000_000) | None = None
    spec: WallpaperSpecFull


class LaminateMaterial(Strict):
    kind: Literal["laminate"]
    name: str = Field(min_length=1, max_length=100)
    price_kop: num(0, 100_000_000) | None = None
    spec: LaminateSpecFull


MaterialIn = Annotated[
    Union[TileMaterial, PaintMaterial, WallpaperMaterial, LaminateMaterial], Field(discriminator="kind")
]


class PriceIn(Strict):
    price_kop: num(0, 100_000_000) | None


# --- відповіді ---------------------------------------------------------------
class RoomOut(BaseModel):
    floor_area_m2: str
    perimeter_m: str
    wall_area_m2: str


class ItemOut(BaseModel):
    kind: str
    material_id: int | None
    quantity: dict
    cost_kop: int | None
    explanation: str


class CalcOut(BaseModel):
    room: RoomOut
    items: list[ItemOut]
    total_kop: int
    prices_complete: bool
