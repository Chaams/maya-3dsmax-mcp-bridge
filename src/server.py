"""Serveur MCP « dcc-bridge » : inspecte, valide et exporte des scènes Maya (.ma/.mb) et 3ds Max (.max).

Lancer :  python -m src.server
"""
from __future__ import annotations

from game_asset_validator import validate
from mcp.server.fastmcp import FastMCP

from . import dcc_runner

mcp = FastMCP("dcc-bridge")


@mcp.tool()
def inspect_scene(dcc: str, scene: str) -> list[dict]:
    """Liste les meshes d'une scène. dcc : « maya » ou « max ». Dimensions renvoyées en mètres."""
    return dcc_runner.inspect_scene(dcc, scene)


@mcp.tool()
def validate_scene(dcc: str, scene: str, profile: str = "pc") -> list[dict]:
    """Valide chaque mesh d'une scène Maya / 3ds Max contre un profil (mobile | pc | hero)."""
    return [validate(a, profile).to_dict() for a in dcc_runner.inspect_scene(dcc, scene)]


@mcp.tool()
def export_fbx(dcc: str, scene: str, fbx_out: str) -> dict:
    """Exporte la scène en FBX, prête pour l'import dans Unreal Engine."""
    return dcc_runner.export_fbx(dcc, scene, fbx_out)


if __name__ == "__main__":
    mcp.run()
