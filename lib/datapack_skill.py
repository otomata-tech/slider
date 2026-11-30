"""Skill autonome « datapack-<charte> » pour l'app Claude (claude.ai, Claude Desktop).

Un zip à importer dans Paramètres > Capacités > Skills : le SKILL.md, le moteur
`lib/datapack.py`, la charte (`tokens.json`) et des exemples de spec. Il tourne
dans le bac à sable Python de l'app, avec openpyxl seul : ni slider, ni
python-pptx, ni réseau. Le SKILL.md reprend celui de la skill `datapack`, dont
seul le bloc d'appel (entre `<!-- cli -->` et `<!-- /cli -->`) change.

Usage :
    from lib.charte import Charte
    from lib.datapack_skill import build_skill
    build_skill(Charte.load("blank"), Path("datapack-blank.zip"))
"""
from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

from .charte import Charte

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "datapack"
CLI_RE = re.compile(r"<!-- cli -->.*?<!-- /cli -->", re.S)
FRONT_RE = re.compile(r"\A---\n.*?\n---\n", re.S)
DATE = (2026, 1, 1, 0, 0, 0)   # zip reproductible : même charte, même octets

CLI_AUTONOME = """Le moteur et la charte sont dans le dossier de cette skill. Appelle son script
par chemin absolu (`SKILL_DIR` = le dossier qui contient ce SKILL.md) ; seul
openpyxl est requis :

```bash
python3 "$SKILL_DIR/datapack.py" --describe          # types de lignes, formats, sources, fonctions autorisés
python3 "$SKILL_DIR/datapack.py" spec.json --check
python3 "$SKILL_DIR/datapack.py" spec.json -o datapack.xlsx
```

Rends ensuite le `.xlsx` à l'utilisateur en fichier téléchargeable."""


def _skill_md(charte: Charte) -> str:
    src = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    if not CLI_RE.search(src) or not FRONT_RE.match(src):
        raise ValueError(f"{SKILL / 'SKILL.md'} : frontmatter ou bloc <!-- cli --> introuvable")
    front = (f"---\nname: datapack-{charte.name}\n"
             f"description: Produire un datapack Excel (.xlsx) à la charte {charte.name} — tableaux "
             f"financiers (P&L, bilan, KPIs, contrôles) mis en forme par le moteur embarqué, jamais à "
             f"la main. À charger dès qu'on demande un datapack, un databook, un onglet Excel « au "
             f"format » ou de mettre des tableaux Excel à la charte.\n---\n")
    return FRONT_RE.sub(lambda _: front, CLI_RE.sub(lambda _: CLI_AUTONOME, src), count=1)


def _examples(charte: Charte) -> list[Path]:
    """Les exemples de la charte s'il y en a (ses sources), sinon ceux du moteur."""
    for d in (charte.root / "exemples", SKILL / "exemples"):
        found = sorted(d.glob("*.json")) if d.is_dir() else []
        if found:
            return found
    raise FileNotFoundError("aucun exemple de spec à embarquer")


def build_skill(charte: Charte, out: Path) -> Path:
    if not charte.tokens.get("excel"):
        raise KeyError(f"charte '{charte.name}' has no 'excel' section")
    top = f"datapack-{charte.name}"
    files = {
        "SKILL.md": _skill_md(charte),
        "datapack.py": (SKILL / "autonome" / "datapack.py").read_text(encoding="utf-8"),
        "moteur/__init__.py": "",
        "moteur/datapack.py": (ROOT / "lib" / "datapack.py").read_text(encoding="utf-8"),
        "charte/tokens.json": json.dumps(charte.tokens, ensure_ascii=False, indent=1) + "\n",
    }
    for ex in _examples(charte):
        files[f"exemples/{ex.name}"] = ex.read_text(encoding="utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            info = zipfile.ZipInfo(f"{top}/{name}", DATE)
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, text)
    return out
