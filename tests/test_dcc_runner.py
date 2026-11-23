"""Tests unitaires purs : conversions d'unités, normalisation, lignes de commande, détection."""
import json

import pytest
from game_asset_validator import validate

from src import dcc_runner


@pytest.mark.parametrize("value,unit,scale,expected", [
    (100, "centimeters", 1.0, 1.0),
    (100, "cm", 1.0, 1.0),
    (1000, "mm", 1.0, 1.0),
    (39.3701, "inches", 1.0, 1.0),
    (1, "inches", 2.54, 0.0645),   # unité système ×2,54 : 1 unité = 6,45 cm
])
def test_to_meters(value, unit, scale, expected):
    assert dcc_runner.to_meters(value, unit, scale) == pytest.approx(expected, rel=1e-3)


def test_unknown_unit_raises():
    with pytest.raises(ValueError):
        dcc_runner.to_meters(1, "parsecs")


RAW_CM = {"unit": "cm", "unit_scale": 1.0, "assets": [
    {"name": "SM_Crate", "tri_count": 1200, "has_uv": True, "materials": 1,
     "scale": [1, 1, 1], "dimensions": [100.0, 100.0, 100.0]}]}


def test_normalize_converts_dimensions_to_meters():
    asset = dcc_runner.normalize(RAW_CM)[0]
    assert asset["dimensions"] == [1.0, 1.0, 1.0]
    assert asset["kind"] == "static_mesh" and asset["textures"] == []


def test_normalized_asset_goes_through_validator():
    assert validate(dcc_runner.normalize(RAW_CM)[0], "mobile").ok


def test_unit_confusion_is_caught_by_huge_dimension_warning():
    """Le même asset (3 m de haut) : en centimètres c'est correct, mais si la scène est
    déclarée en mètres, la dimension lue (300 m) déclenche l'avertissement d'unités."""
    asset_raw = {**RAW_CM["assets"][0], "dimensions": [100.0, 100.0, 300.0]}
    correct = dcc_runner.normalize({**RAW_CM, "assets": [asset_raw]})[0]
    confused = dcc_runner.normalize({**RAW_CM, "unit": "meters", "assets": [asset_raw]})[0]
    assert correct["dimensions"] == [1.0, 1.0, 3.0]
    assert "DIMENSION_HUGE" not in {i.code for i in validate(correct, "pc").issues}
    assert "DIMENSION_HUGE" in {i.code for i in validate(confused, "pc").issues}


def test_build_command_per_dcc():
    assert dcc_runner.build_command("maya", "mayapy.exe", "s.py") == ["mayapy.exe", "s.py"]
    cmd = dcc_runner.build_command("max", "3dsmaxbatch.exe", "s.py")
    assert cmd[:2] == ["3dsmaxbatch.exe", "s.py"]


def test_env_carries_args_and_output_path():
    env = dcc_runner.build_env({"scene": "a.max"}, "out.json")
    assert json.loads(env["DCC_ARGS"]) == {"scene": "a.max"} and env["DCC_OUT"] == "out.json"


def test_unsupported_dcc():
    with pytest.raises(ValueError):
        dcc_runner.find_executable("cinema4d")


def test_missing_dcc_raises(monkeypatch):
    monkeypatch.delenv("MAYA_ROOT", raising=False)
    monkeypatch.setattr(dcc_runner.glob, "glob", lambda *_: [])
    with pytest.raises(dcc_runner.DccNotFound):
        dcc_runner.find_executable("maya")
