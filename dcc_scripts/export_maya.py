"""Exécuté par mayapy : exporte la scène en FBX.  DCC_ARGS = {"scene": ..., "fbx": ...}"""
import json
import os

from maya import cmds, standalone

args = json.loads(os.environ["DCC_ARGS"])
standalone.initialize(name="python")
try:
    cmds.loadPlugin("fbxmaya", quiet=True)
    cmds.file(args["scene"], open=True, force=True)
    cmds.file(args["fbx"], force=True, type="FBX export", exportAll=True, options="v=0")
    result = {"ok": os.path.exists(args["fbx"]), "fbx": args["fbx"]}
finally:
    standalone.uninitialize()

with open(os.environ["DCC_OUT"], "w", encoding="utf-8") as fh:
    json.dump(result, fh)
