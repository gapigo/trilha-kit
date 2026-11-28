"""Núcleo do contrato humano × IA. Só biblioteca padrão (Python 3.8+), qualquer SO.

O vault é descoberto pela posição deste arquivo: <vault>/<zona_ia>/_setup/.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
CONTRATO = json.loads((KIT / "contrato.json").read_text(encoding="utf-8"))
ZONA = CONTRATO["zona_ia"]
VAULT = KIT.parents[len(Path(ZONA).parts)]  # sobe de _setup e da zona até a raiz
FM = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.S)


def norm(p: str | Path) -> str:
    """Caminho absoluto, real e comparável em qualquer SO (minúsculo no Windows/mac)."""
    real = os.path.realpath(os.path.abspath(os.path.expanduser(str(p))))
    return os.path.normcase(real)


def dentro(path: str | Path, base: str | Path) -> bool:
    p, b = norm(path), norm(base)
    return p == b or p.startswith(b.rstrip(os.sep) + os.sep)


def rel(path: str | Path) -> str:
    return Path(os.path.relpath(norm(path), norm(VAULT))).as_posix()


# ------------------------------------------------------------------ regras


def pode_escrever(path: str | Path) -> tuple[bool, str]:
    """A IA pode escrever neste caminho? (True, '') ou (False, motivo)."""
    if not dentro(path, VAULT):
        return True, ""
    if any(dentro(path, VAULT / p) for p in CONTRATO["protegidos"]):
        return False, f"'{rel(path)}' é a configuração do contrato: só o humano altera."
    if dentro(path, VAULT / ZONA):
        return True, ""
    if any(dentro(path, VAULT / p) for p in CONTRATO.get("liberados", [])):
        return True, ""
    return False, (
        f"'{rel(path)}' é do usuário. No vault a IA só escreve em '{ZONA}/' "
        f"(com frontmatter 'autor: {CONTRATO['marcas']['autor']}' e "
        f"'cssclasses: [{CONTRATO['marcas']['cssclass']}]'). Leia, cite e sugira, mas não escreva."
    )


# ------------------------------------------------------------- frontmatter


def carimbar(path: Path) -> bool:
    """Garante as marcas de IA no frontmatter. Retorna True se alterou."""
    autor, css = CONTRATO["marcas"]["autor"], CONTRATO["marcas"]["cssclass"]
    text = path.read_text(encoding="utf-8", errors="replace")
    m = FM.match(text)
    fm = m.group(1) if m else ""
    lines = fm.splitlines() if fm else []
    tem_autor = any(re.match(rf"^autor:\s*{re.escape(autor)}\s*$", l) for l in lines)
    tem_css = bool(re.search(rf"^cssclasses:.*\b{re.escape(css)}\b", fm, re.M)) or bool(
        re.search(
            rf"^cssclasses:\s*\n(?:\s*-.*\n)*?\s*-\s*{re.escape(css)}\s*$", fm, re.M
        )
    )
    if tem_autor and tem_css:
        return False
    if not tem_autor:
        lines.insert(0, f"autor: {autor}")
    if not tem_css:
        for i, line in enumerate(lines):
            inline = re.match(r"^cssclasses:\s*\[(.*)\]\s*$", line)
            if inline:
                items = [x.strip() for x in inline.group(1).split(",") if x.strip()]
                lines[i] = "cssclasses: [" + ", ".join(items + [css]) + "]"
                break
            if re.match(r"^cssclasses:\s*$", line):
                lines.insert(i + 1, f"  - {css}")
                break
        else:
            lines.insert(1, f"cssclasses: [{css}]")
    corpo = text[m.end() :] if m else text
    path.write_text("---\n" + "\n".join(lines) + "\n---\n" + corpo, encoding="utf-8")
    return True


def parece_ia(path: Path) -> bool:
    try:
        head = path.read_text(encoding="utf-8", errors="replace")[:3000]
    except OSError:
        return False
    m = FM.match(head)
    return bool(m) and any(s in m.group(1) for s in CONTRATO["sinais_de_ia"])


# ------------------------------------------------------------- utilidades


def avisar(titulo: str, corpo: str) -> None:
    """Notificação nativa, melhor esforço, em qualquer SO."""
    try:
        if sys.platform.startswith("linux"):
            subprocess.run(
                ["notify-send", "-a", "Obsidian", titulo, corpo],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        elif sys.platform == "darwin":
            esc = lambda s: s.replace("\\", "\\\\").replace('"', '\\"')
            subprocess.run(
                [
                    "osascript",
                    "-e",
                    f'display notification "{esc(corpo)}" with title "{esc(titulo)}"',
                ],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        elif os.name == "nt":
            ps = (
                "Add-Type -AssemblyName System.Windows.Forms;"
                "$n=New-Object System.Windows.Forms.NotifyIcon;$n.Icon=[System.Drawing.SystemIcons]::Information;"
                "$n.Visible=$true;$n.ShowBalloonTip(10000,$env:T,$env:B,'Warning');Start-Sleep 11;$n.Dispose()"
            )
            subprocess.Popen(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                env={**os.environ, "T": titulo, "B": corpo},
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
    except OSError:
        pass


def estado_dir() -> Path:
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library/Application Support"
    else:
        base = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local/state"))
    d = base / "vault-ia"
    d.mkdir(parents=True, exist_ok=True)
    return d
