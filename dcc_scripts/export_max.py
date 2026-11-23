"""Exécuté par 3dsmaxbatch (pymxs) : exporte la scène en FBX.  DCC_ARGS = {"scene": ..., "fbx": ...}"""
import json
import os

from pymxs import runtime as rt

args = json.loads(os.environ["DCC_ARGS"])
rt.loadMaxFile(args["scene"], quiet=True)
rt.exportFile(args["fbx"], rt.name("noPrompt"), using=rt.FBXEXP)

result = {"ok": os.path.exists(args["fbx"]), "fbx": args["fbx"]}
with open(os.environ["DCC_OUT"], "w", encoding="utf-8") as fh:
    json.dump(result, fh)
