"""Exécuté par 3dsmaxbatch (pymxs) : extrait un descripteur par objet géométrique de la scène.

Entrées : variable DCC_ARGS = {"scene": "chemin .max"} ; sortie : fichier DCC_OUT (JSON).
"""
import json
import os

from pymxs import runtime as rt

args = json.loads(os.environ["DCC_ARGS"])
rt.loadMaxFile(args["scene"], quiet=True)

assets = []
for obj in rt.objects:
    if rt.superClassOf(obj) != rt.GeometryClass:
        continue
    mesh = rt.snapshotAsMesh(obj)
    try:
        tri_count = int(mesh.numfaces)
        has_uv = bool(rt.meshop.getMapSupport(mesh, 1))
    finally:
        rt.delete(mesh)
    material = obj.material
    if material is None:
        n_materials = 0
    elif rt.classOf(material) == rt.Multimaterial:
        n_materials = len(material.materialList)
    else:
        n_materials = 1
    bb_min, bb_max = rt.nodeGetBoundingBox(obj, rt.Matrix3(1))  # boîte englobante dans l'espace du monde
    assets.append({
        "name": str(obj.name),
        "tri_count": tri_count,
        "has_uv": has_uv,
        "materials": n_materials,
        "scale": [round(obj.scale.x, 6), round(obj.scale.y, 6), round(obj.scale.z, 6)],
        "dimensions": [float(bb_max.x - bb_min.x), float(bb_max.y - bb_min.y), float(bb_max.z - bb_min.z)],
    })

result = {"unit": str(rt.units.SystemType).lstrip("#"), "unit_scale": float(rt.units.SystemScale), "assets": assets}
with open(os.environ["DCC_OUT"], "w", encoding="utf-8") as fh:
    json.dump(result, fh)
