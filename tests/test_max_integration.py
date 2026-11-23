"""Tests d'intégration avec le VRAI 3ds Max (batch, ≈ 40 s de démarrage par appel). Ignorés si 3ds Max est absent."""
import pytest
from game_asset_validator import validate

from src import dcc_runner

try:
    dcc_runner.find_executable("max")
    HAS_MAX = True
except dcc_runner.DccNotFound:
    HAS_MAX = False

pytestmark = pytest.mark.skipif(not HAS_MAX, reason="3ds Max non installé")


@pytest.fixture(scope="module")
def scene(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("max") / "crate.max")
    assert dcc_runner.run_script("max", "make_test_scene_max.py", {"scene": path})["ok"]
    return path


def test_inspect_reads_real_scene(scene):
    assets = dcc_runner.inspect_scene("max", scene)
    assert len(assets) == 1
    asset = assets[0]
    assert asset["name"] == "SM_TestCrate"
    assert asset["tri_count"] == 12 and asset["has_uv"] and asset["materials"] == 1
    assert asset["scale"] == [1.0, 1.0, 1.0]
    assert all(d > 0 for d in asset["dimensions"])


def test_scene_passes_mobile_validation(scene):
    assert validate(dcc_runner.inspect_scene("max", scene)[0], "mobile").ok


def test_export_fbx_writes_file(scene, tmp_path):
    out = str(tmp_path / "crate.fbx")
    assert dcc_runner.export_fbx("max", scene, out)["ok"]
    assert (tmp_path / "crate.fbx").stat().st_size > 0
