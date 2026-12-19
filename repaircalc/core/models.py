"""Вхідні та вихідні структури підсистеми розрахунку. Жодних залежностей від API чи бази."""
from dataclasses import dataclass, field
from decimal import Decimal


@dataclass(frozen=True)
class Opening:
    kind: str  # "door" або "window"
    width: Decimal  # м
    height: Decimal  # м


@dataclass(frozen=True)
class Room:
    length: Decimal  # a, м
    width: Decimal  # b, м
    height: Decimal  # h, м
    openings: tuple[Opening, ...] = ()


@dataclass(frozen=True)
class Geometry:
    floor_area: Decimal  # S_п, м²
    perimeter: Decimal  # P, м
    wall_area: Decimal  # S_ст, м²
    door_width: Decimal  # b_д, м


@dataclass(frozen=True)
class TileSpec:
    length_mm: int
    width_mm: int
    joint_mm: int
    pcs_per_box: int


@dataclass(frozen=True)
class PaintSpec:
    coverage_ml_m2: int
    can_volume_ml: int


@dataclass(frozen=True)
class WallpaperSpec:
    roll_width_mm: int
    roll_length_mm: int
    repeat_mm: int
    trim_mm: int


@dataclass(frozen=True)
class LaminateSpec:
    pack_area_cm2: int


@dataclass(frozen=True)
class Item:
    """Позиція розрахунку: тип матеріалу, його характеристики й параметри застосування."""

    kind: str
    spec: object
    price_kop: int | None = None
    surface: str = "floor"  # плитка: floor / walls
    layout: str = "straight"  # плитка, ламінат: straight / diagonal
    layers: int = 2  # фарба
    waste_percent: Decimal | None = None  # None -> значення за замовчуванням
    material_id: int | None = None


@dataclass(frozen=True)
class ItemResult:
    kind: str
    material_id: int | None
    quantity: dict
    packs: int
    cost_kop: int | None
    explanation: str


@dataclass(frozen=True)
class CalcResult:
    geometry: Geometry
    items: list[ItemResult] = field(default_factory=list)
    total_kop: int = 0
    prices_complete: bool = True
