#!/usr/bin/env python3
"""Guarda do contrato: roda agendado em cada computador.

* Carimba (autor: ia + cssclasses: [ia]) todo .md da zona da IA que estiver sem marca.
* Fora da zona NUNCA altera nada: só avisa se achar nota com sinais de IA.

Uso: python guard.py [--quiet]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrato_core import CONTRATO, VAULT, ZONA, avisar, carimbar, dentro, estado_dir, parece_ia, rel  # noqa: E402

IGNORAR = {".obsidian", ".trash", ".git"}


def main() -> int:
  quiet = "--quiet" in sys.argv
  carimbados, suspeitos = [], []
  protegidos = [VAULT / p for p in CONTRATO["protegidos"]]

  for p in (VAULT / ZONA).rglob("*.md"):
    if any(dentro(p, d) for d in protegidos):
      continue
    try:
      if carimbar(p):
        carimbados.append(rel(p))
    except OSError:
      pass

  raiz_ia = set(CONTRATO["arquivos_ia_na_raiz"])
  for p in VAULT.rglob("*.md"):
    r = rel(p)
    partes = Path(r).parts
    if partes[0] in IGNORAR or dentro(p, VAULT / ZONA) or r in raiz_ia:
      continue
    if parece_ia(p):
      suspeitos.append(r)

  estado = estado_dir() / "suspeitos.json"
  try:
    vistos = set(json.loads(estado.read_text(encoding="utf-8")))
  except (OSError, ValueError):
    vistos = set()
  novos = [s for s in suspeitos if s not in vistos]
  estado.write_text(json.dumps(sorted(suspeitos), ensure_ascii=False), encoding="utf-8")

  if novos:
    avisar(f"🤖 Conteúdo de IA fora de {ZONA}/",
           "\n".join(novos[:5]) + ("\n…" if len(novos) > 5 else "") +
           f"\nMova para {ZONA}/ ou reescreva com suas palavras.")
  if not quiet:
    for c in carimbados:
      print(f"carimbado como IA: {c}")
    for s in suspeitos:
      print(f"ATENÇÃO, IA fora da zona: {s}")
    if not carimbados and not suspeitos:
      print("ok: contrato respeitado")
  return 1 if suspeitos else 0


if __name__ == "__main__":
  sys.exit(main())
