#!/usr/bin/env python3
"""Baixa o código dos plugins da comunidade listados em <vault>/.obsidian/community-plugins.json.
O kit traz só as configurações (manifest.json + data.json, sem chaves); o código vem do GitHub de cada plugin.
    python3 baixar-plugins.py <vault>
"""
import json
import sys
import urllib.request
from pathlib import Path

LISTA = "https://raw.githubusercontent.com/obsidianmd/obsidian-releases/master/community-plugins.json"
FORA_DA_LISTA = {  # plugins que saíram da lista oficial mas seguem com releases no GitHub
    "obsidian-to-anki-plugin": "Pseudonium/Obsidian_to_Anki",
    "obsidian-tabs": "gitobsidiantutorial/obsidian-tabs",
    "sliding-panes-obsidian": "deathau/sliding-panes-obsidian",
    "simple-embeds": "samwarnick/obsidian-simple-embeds",
}


def baixar(url: str) -> bytes | None:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "trilha-kit"}), timeout=60) as r:
            return r.read()
    except Exception:
        return None


def main():
    vault = Path(sys.argv[1]).expanduser()
    obs = vault / ".obsidian"
    ids = json.loads((obs / "community-plugins.json").read_text())
    repos = {p["id"]: p["repo"] for p in json.loads(baixar(LISTA) or b"[]")}
    repos = {**FORA_DA_LISTA, **repos}
    if not repos:
        sys.exit("não consegui baixar a lista de plugins do Obsidian (sem internet?)")
    for pid in ids:
        pasta = obs / "plugins" / pid
        if (pasta / "main.js").exists():
            print(f"  = {pid} (já tem)")
            continue
        repo = repos.get(pid)
        if not repo:
            print(f"  ⚠️ {pid}: não está na lista oficial — instale pelo Obsidian")
            continue
        base = f"https://github.com/{repo}/releases/latest/download/"
        main_js = baixar(base + "main.js")
        if not main_js:
            print(f"  ⚠️ {pid}: falhou o download — instale pelo Obsidian (Configurações → Plugins da comunidade)")
            continue
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "main.js").write_bytes(main_js)
        for extra in ("manifest.json", "styles.css"):
            b = baixar(base + extra)
            if b:
                (pasta / extra).write_bytes(b)
        print(f"  ✓ {pid}")


if __name__ == "__main__":
    main()
