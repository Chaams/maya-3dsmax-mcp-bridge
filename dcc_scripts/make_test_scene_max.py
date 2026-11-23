"""Exécuté par 3dsmaxbatch : crée une scène de test (une caisse 100 x 100 x 100 unités) et l'enregistre en .max.
DCC_ARGS = {"scene": "chemin de sortie .max"}"""
import json
import os

from pymxs import runtime as rt

args = json.loads(os.environ["DCC_ARGS"])
rt.resetMaxFile(rt.name("noPrompt"))
box = rt.Box(length=100, width=100, height=100)
box.name = "SM_TestCrate"
box.mapcoords = True  # génère les UV
box.material = rt.StandardMaterial()
rt.saveMaxFile(args["scene"])
with open(os.environ["DCC_OUT"], "w", encoding="utf-8") as fh:
    json.dump({"ok": os.path.exists(args["scene"])}, fh)
