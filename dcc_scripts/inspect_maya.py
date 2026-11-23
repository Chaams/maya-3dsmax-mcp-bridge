"""Exécuté par mayapy : extrait un descripteur par mesh de la scène.

Entrées : variable DCC_ARGS = {"scene": "chemin .ma/.mb"} ; sortie : fichier DCC_OUT (JSON).
"""
import json
import os

from maya import cmds, standalone

args = json.loads(os.environ["DCC_ARGS"])
standalone.initialize(name="python")
try:
    cmds.file(args["scene"], open=True, force=True)
    assets = []
    for shape in cmds.ls(type="mesh", noIntermediate=True, long=True) or []:
        transform = cmds.listRelatives(shape, parent=True, fullPath=True)[0]
        bbox = cmds.exactWorldBoundingBox(transform)  # xmin ymin zmin xmax ymax zmax
        shading = set(cmds.listConnections(shape, type="shadingEngine") or [])
        assets.append({
            "name": transform.split("|")[-1],
            "tri_count": int(cmds.polyEvaluate(shape, triangle=True)),
            "has_uv": cmds.polyEvaluate(shape, uvcoord=True) > 0,
            "materials": len(shading),
            "scale": [round(s, 6) for s in cmds.getAttr(transform + ".scale")[0]],
            "dimensions": [bbox[3] - bbox[0], bbox[4] - bbox[1], bbox[5] - bbox[2]],
        })
    result = {"unit": cmds.currentUnit(query=True, linear=True), "unit_scale": 1.0, "assets": assets}
finally:
    standalone.uninitialize()

with open(os.environ["DCC_OUT"], "w", encoding="utf-8") as fh:
    json.dump(result, fh)
