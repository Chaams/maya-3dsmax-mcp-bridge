"""Pilote Autodesk Maya (mayapy) et 3ds Max (3dsmaxbatch) en mode batch, sans interface.

Les scripts qui s'exécutent dans le logiciel reçoivent leurs paramètres par la variable d'environnement
DCC_ARGS (JSON) et écrivent leur résultat dans le fichier indiqué par DCC_OUT : c'est la même mécanique
pour les deux logiciels. Les conversions d'unités et la normalisation des descripteurs sont faites ici, en Python pur.
"""
from __future__ import annotations

import glob
import json
import os
import subprocess
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "dcc_scripts"
SUPPORTED = ("maya", "max")

# mètres par unité
UNIT_TO_M = {
    "millimeters": 0.001, "mm": 0.001, "centimeters": 0.01, "cm": 0.01, "meters": 1.0, "m": 1.0,
    "kilometers": 1000.0, "km": 1000.0, "inches": 0.0254, "in": 0.0254, "feet": 0.3048, "ft": 0.3048,
    "yards": 0.9144, "yd": 0.9144,
}


class DccNotFound(RuntimeError):
    pass


def find_executable(dcc: str) -> str:
    if dcc not in SUPPORTED:
        raise ValueError(f"logiciel non supporté : {dcc!r} (choix : {', '.join(SUPPORTED)})")
    env_name, pattern = (
        ("MAYA_ROOT", r"C:\Program Files\Autodesk\Maya*\bin\mayapy.exe") if dcc == "maya"
        else ("MAX_ROOT", r"C:\Program Files\Autodesk\3ds Max*\3dsmaxbatch.exe")
    )
    root = os.environ.get(env_name)
    if root:
        exe = Path(root) / ("bin/mayapy.exe" if dcc == "maya" else "3dsmaxbatch.exe")
        if exe.exists():
            return str(exe)
    found = sorted(glob.glob(pattern))
    if found:
        return found[-1]
    raise DccNotFound(f"{dcc} introuvable : définissez {env_name} (dossier d'installation)")


def build_command(dcc: str, exe: str, script: str) -> list[str]:
    if dcc == "maya":
        return [exe, script]
    return [exe, script, "-v", "5"]


def build_env(args: dict, out_file: str) -> dict[str, str]:
    env = dict(os.environ)
    env["DCC_ARGS"] = json.dumps(args)
    env["DCC_OUT"] = out_file
    return env


def to_meters(value: float, unit: str, unit_scale: float = 1.0) -> float:
    factor = UNIT_TO_M.get(unit.lower())
    if factor is None:
        raise ValueError(f"unité inconnue : {unit!r}")
    return value * factor * unit_scale


def normalize(raw: dict) -> list[dict]:
    """Convertit la sortie brute d'un script DCC en descripteurs d'assets (dimensions en mètres)."""
    unit, scale = raw.get("unit", "meters"), raw.get("unit_scale", 1.0)
    assets = []
    for a in raw["assets"]:
        a = dict(a)
        a["dimensions"] = [round(to_meters(d, unit, scale), 4) for d in a.get("dimensions", [])]
        a.setdefault("kind", "static_mesh")
        a.setdefault("textures", [])
        assets.append(a)
    return assets


def run_script(dcc: str, script_name: str, args: dict, timeout: int = 300) -> dict:
    exe = find_executable(dcc)
    with tempfile.TemporaryDirectory() as tmp:
        out_file = str(Path(tmp) / "out.json")
        proc = subprocess.run(build_command(dcc, exe, str(SCRIPTS / script_name)),
                              env=build_env(args, out_file), capture_output=True, text=True, timeout=timeout,
                              stdin=subprocess.DEVNULL)
        if not Path(out_file).exists():
            raise RuntimeError(f"{dcc} n'a pas produit de résultat (code {proc.returncode}) :\n"
                               f"{(proc.stdout + proc.stderr).replace(chr(0), '')[-1200:]}")
        return json.loads(Path(out_file).read_text(encoding="utf-8"))


def inspect_scene(dcc: str, scene: str) -> list[dict]:
    return normalize(run_script(dcc, f"inspect_{dcc}.py", {"scene": scene}))


def export_fbx(dcc: str, scene: str, fbx_out: str) -> dict:
    return run_script(dcc, f"export_{dcc}.py", {"scene": scene, "fbx": fbx_out})
