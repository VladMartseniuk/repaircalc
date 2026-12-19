from decimal import Decimal as D

import pytest

from repaircalc.core.errors import DomainError
from repaircalc.core.geometry import compute_geometry
from repaircalc.core.models import Room, WallpaperSpec
from repaircalc.core.wallpaper import calc_wallpaper


def test_control_wallpaper(wallpaper_spec, room):
    strips, per_roll, rolls, strip_len, *_ = calc_wallpaper(wallpaper_spec, compute_geometry(room), room.height)
    assert (strips, per_roll, rolls) == (25, 3, 9)
    assert strip_len == D("2.8")


def test_taller_ceiling_reduces_strips_per_roll(wallpaper_spec, room):
    tall = Room(room.length, room.width, D("3.4"), room.openings)
    strips, per_roll, rolls, *_ = calc_wallpaper(wallpaper_spec, compute_geometry(tall), tall.height)
    assert (strips, per_roll, rolls) == (25, 2, 13)


def test_pattern_repeat_rounds_strip_length(room):
    spec = WallpaperSpec(530, 10050, 640, 100)
    _, per_roll, _, strip_len, *_ = calc_wallpaper(spec, compute_geometry(room), room.height)
    assert strip_len == D("3.2")
    assert per_roll == 3


def test_no_door_uses_full_perimeter(wallpaper_spec, bare_room):
    strips, *_ = calc_wallpaper(wallpaper_spec, compute_geometry(bare_room), bare_room.height)
    assert strips == 27  # ⌈14 / 0,53⌉


def test_strip_longer_than_roll(room):
    spec = WallpaperSpec(530, 2500, 0, 100)
    with pytest.raises(DomainError) as e:
        calc_wallpaper(spec, compute_geometry(room), room.height)
    assert e.value.code == "STRIP_LONGER_THAN_ROLL"
