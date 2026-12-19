import copy
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from repaircalc.core.models import (Item, LaminateSpec, Opening, PaintSpec, Room, TileSpec, WallpaperSpec)
from repaircalc.main import create_app

D = Decimal


@pytest.fixture
def room():
    """Контрольна кімната з ЛР2: 4 × 3 м, h = 2,7 м, двері 0,9 × 2,1 і вікно 1,4 × 1,4."""
    return Room(D("4.0"), D("3.0"), D("2.7"),
                (Opening("door", D("0.9"), D("2.1")), Opening("window", D("1.4"), D("1.4"))))


@pytest.fixture
def bare_room():
    return Room(D("4.0"), D("3.0"), D("2.7"))


@pytest.fixture
def tile_spec():
    return TileSpec(300, 300, 3, 11)


@pytest.fixture
def paint_spec():
    return PaintSpec(100, 2500)


@pytest.fixture
def wallpaper_spec():
    return WallpaperSpec(530, 10050, 0, 100)


@pytest.fixture
def laminate_spec():
    return LaminateSpec(24000)


@pytest.fixture
def control_items(tile_spec, paint_spec, wallpaper_spec, laminate_spec):
    return [
        Item("tile", tile_spec, 85000, waste_percent=D(10), material_id=1),
        Item("paint", paint_spec, 62000, layers=2, waste_percent=D(10), material_id=2),
        Item("wallpaper", wallpaper_spec, 54000, material_id=3),
        Item("laminate", laminate_spec, 115000, waste_percent=D(7), material_id=4),
    ]


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(str(tmp_path / "test.db"))) as c:
        yield c


CONTROL_REQUEST = {
    "room": {
        "length_m": "4.0", "width_m": "3.0", "height_m": "2.7",
        "openings": [
            {"kind": "door", "width_m": "0.9", "height_m": "2.1"},
            {"kind": "window", "width_m": "1.4", "height_m": "1.4"},
        ],
    },
    "items": [
        {"kind": "tile", "material_id": 1, "surface": "floor", "layout": "straight", "waste_percent": "10"},
        {"kind": "paint", "material_id": 2, "layers": 2, "waste_percent": "10"},
        {"kind": "wallpaper", "material_id": 3},
        {"kind": "laminate", "material_id": 4, "waste_percent": "7"},
    ],
}


@pytest.fixture
def req():
    """Копія контрольного запиту, яку можна змінювати в тесті."""
    return copy.deepcopy(CONTROL_REQUEST)
