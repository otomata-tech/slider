#!/usr/bin/env python3
"""Datapack Excel à la charte : point d'entrée de la skill autonome.

Le moteur (`moteur/`) et la charte (`charte/tokens.json`) sont embarqués à côté :
seul openpyxl est requis. Usage : voir SKILL.md.
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

from moteur.datapack import cli  # noqa: E402

charte = SimpleNamespace(name=ICI.name, tokens=json.loads((ICI / "charte" / "tokens.json").read_text(encoding="utf-8")))
sys.exit(cli(sys.argv[1:], charte, "datapack.py"))
