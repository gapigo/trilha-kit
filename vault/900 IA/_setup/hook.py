#!/usr/bin/env python3
"""Trava de escrita para agentes de IA (Claude Code e qualquer ferramenta com hooks).

Modo hook (Claude Code PreToolUse): recebe o JSON do evento no stdin e nega
Edit/Write/MultiEdit/NotebookEdit fora da zona da IA.

Modo manual, para outros agentes ou scripts:
  python hook.py --pode "<caminho>"   -> sai 0 se pode, 2 se não pode (motivo no stderr)
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrato_core import pode_escrever  # noqa: E402


def main() -> int:
  if len(sys.argv) == 3 and sys.argv[1] == "--pode":
    ok, motivo = pode_escrever(sys.argv[2])
    if not ok:
      print(motivo, file=sys.stderr)
    return 0 if ok else 2

  try:
    evento = json.load(sys.stdin)
  except ValueError:
    return 0
  entrada = evento.get("tool_input") or {}
  alvo = entrada.get("file_path") or entrada.get("notebook_path") or ""
  if not alvo:
    return 0
  alvo = os.path.join(evento.get("cwd") or os.getcwd(), os.path.expanduser(alvo))
  ok, motivo = pode_escrever(alvo)
  if not ok:
    print(json.dumps({"hookSpecificOutput": {
      "hookEventName": "PreToolUse",
      "permissionDecision": "deny",
      "permissionDecisionReason": "Contrato humano × IA: " + motivo,
    }}, ensure_ascii=False))
  return 0


if __name__ == "__main__":
  sys.exit(main())
