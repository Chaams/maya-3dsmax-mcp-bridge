# maya-3dsmax-mcp-bridge

Serveur **MCP** qui inspecte, valide et exporte des scènes **Autodesk Maya** (`.ma`/`.mb`, via `mayapy`) et **3ds Max** (`.max`, via `3dsmaxbatch` + `pymxs`), en mode batch, sans interface.

| Outil MCP | Rôle |
|---|---|
| `inspect_scene(dcc, scene)` | Triangles, UV, matériaux, échelle, dimensions **converties en mètres** de chaque mesh |
| `validate_scene(dcc, scene, profile)` | Valide chaque mesh avec [game-asset-validator](https://github.com/Chaams/game-asset-validator) |
| `export_fbx(dcc, scene, fbx_out)` | Exporte la scène en FBX, prête pour [unreal-mcp-bridge](https://github.com/Chaams/unreal-mcp-bridge) |

Même mécanique pour les deux logiciels : le script qui s'exécute dans le logiciel reçoit ses paramètres par la variable
`DCC_ARGS` (JSON) et écrit son résultat dans `DCC_OUT` ; la normalisation (unités → mètres) se fait en Python pur.

```bash
pip install -r requirements.txt
pytest -v          # 13 tests purs + 3 tests réels avec 3ds Max (ignorés si absent ; ≈ 6 min : Max démarre à chaque appel)
python -m src.server
```

Variables : `MAX_ROOT`, `MAYA_ROOT` (sinon détection dans `C:\Program Files\Autodesk`).

## Ce qui est testé — et ce qui ne l'est pas
- **3ds Max 2024 : testé en réel.** Une scène créée par `pymxs` est inspectée (12 triangles, UV, échelle 1, dimensions) et exportée en FBX.
- **Maya : scripts écrits, NON exécutés** (Maya n'est pas installé dans l'environnement de création). La logique commune (unités, normalisation,
  commandes) est testée ; `inspect_maya.py` / `export_maya.py` doivent être validés dans votre Maya (`mayapy`, plugin `fbxmaya`).
- Les textures ne sont pas encore lues pour Max et Maya (liste vide).
