#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""trilha — motor de trilhas de aprendizado com provas (notas, código, Anki).

Comandos:
  trilha                      abre o app (inicia o servidor se precisar)
  trilha serve                só o servidor (127.0.0.1)
  trilha status [--json]      resumo: hoje, próximos itens, progresso e prova por matéria
  trilha item ID              provas de um item (drop/chefão)
  trilha tick ID / untick ID  marca/desmarca um item na nota de fase
  trilha validar              checa todas as trilhas
  trilha nova ID "Nome"       cria uma trilha nova (esqueleto) no vault
  trilha lousa ID [--gerar]   abre a lousa (página para copiar) do drop; --gerar pede ao Claude
  trilha lousa arquivo.json   renderiza e abre qualquer lousa escrita à mão ou por um agente
Opção global: --trilha ID (padrão: a primeira encontrada).
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import http.server
import json
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.parse
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tutor  # noqa: E402  (chat, cronômetro, aquecimento)
import lousa  # noqa: E402  (a lousa para copiar de cada aula)
CONFIG_PATH = Path(os.environ.get("TRILHA_CONFIG", "~/.config/trilha/config.yaml")).expanduser()
DEFAULT_CONFIG = {
    "vault": "~/Obsidian/Trilha",
    "vault_nome": "Obsidian",  # nome usado nos links obsidian://
    "zona_ia": "900 IA",  # onde ficam as trilhas (e a única pasta que o motor edita)
    "excluir_notas": ["900 IA", "Templates", ".obsidian", ".trash"],
    "codigo": ["~/Projects/datasets-lab"],
    "anki": "~/.local/share/Anki2/Usuário 1/collection.anki2",
    "porta": 7531,
    "foco_obsidian": True,  # ▶ Estudar fecha as outras abas/pop-outs do Obsidian (barras laterais e abas fixadas ficam)
    "pasta_caderno": "100 Ensino/Cadernos",  # caderno de aula dele (rascunho); o Zettelkasten é só para nota permanente
    "pasta_zettel": "000 Zettelkasten",
}
DEFAULT_PROVA = {  # pesos do placar de prova (somam 100)
    "feito": 20, "nota": 25, "desenho": 10, "codigo": 20, "cards": 10, "fixado": 15,
    "min_palavras_nota": 40, "dias_revisando": 14, "ivl_fixado": 21,
}
DIAS = ["seg", "ter", "qua", "qui", "sex", "sab", "dom"]
TASK_RE = re.compile(r"^(\s*)- \[([ xX])\] (.+)$")
BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
FRONT_RE = re.compile(r"^---\n(.*?)\n---\n?", re.S)
DRAW_RE = re.compile(r"!\[\[[^\]]+\.(png|jpe?g|webp|gif|svg|excalidraw(\.md)?)(\|[^\]]*)?\]\]|\.excalidraw", re.I)
ANKI_ID_RE = re.compile(r"<!--ID: (\d+)-->")
CODE_EXT = {".ipynb", ".py", ".md", ".r", ".jl", ".sql"}
SKIP_DIRS = {".venv", "venv", "node_modules", ".git", "data", "__pycache__", ".ipynb_checkpoints"}


# ---------------------------------------------------------------- config / descoberta
def load_config() -> dict:
    if not CONFIG_PATH.exists():
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(yaml.safe_dump(DEFAULT_CONFIG, allow_unicode=True, sort_keys=False))
    cfg = {**DEFAULT_CONFIG, **(yaml.safe_load(CONFIG_PATH.read_text()) or {})}
    cfg["vault_path"] = Path(cfg["vault"]).expanduser()
    cfg["zona_path"] = cfg["vault_path"] / cfg["zona_ia"]
    return cfg


def find_trilhas(cfg) -> list[Path]:
    return sorted(cfg["zona_path"].rglob("trilha.yaml"))


def load_trilha(path: Path) -> dict:
    t = yaml.safe_load(path.read_text()) or {}
    t["_dir"] = path.parent
    t["_file"] = path
    return t


def pick_trilha(cfg, tid: str | None) -> dict:
    ts = [load_trilha(p) for p in find_trilhas(cfg)]
    if not ts:
        sys.exit("Nenhuma trilha.yaml encontrada em " + str(cfg["zona_path"]))
    if tid:
        for t in ts:
            if t.get("id") == tid:
                return t
        sys.exit(f"Trilha '{tid}' não encontrada. Existem: {', '.join(t.get('id', '?') for t in ts)}")
    return ts[0]


# ---------------------------------------------------------------- itens (drops) nas notas de fase
def item_id(text: str, note_stem: str, livre_n: int) -> tuple[str, str]:
    m = BOLD_RE.search(text)
    if "🐉" in text:
        tok = m.group(1).replace("Chefão", "").strip() if m else note_stem
        return f"chefao-{tok}", "chefao"
    if m:
        return m.group(1).strip(), "drop"
    if "Drop livre" in text:
        return f"livre:{note_stem}:{livre_n}", "livre"
    return f"item:{note_stem}:{livre_n}", "drop"


def parse_note_items(note_path: Path) -> list[dict]:
    items, livre = [], 0
    if not note_path.exists():
        return items
    for ln, line in enumerate(note_path.read_text(encoding="utf-8").splitlines()):
        m = TASK_RE.match(line)
        if not m:
            continue
        text = m.group(3)
        if "Drop livre" in text and "**" not in text:
            livre += 1
        iid, kind = item_id(text, note_path.stem, livre)
        titulo = BOLD_RE.sub("", text, count=1 if kind != "chefao" else 1).strip(" -—")
        items.append({"id": iid, "tipo": kind, "feito": m.group(2).lower() == "x",
                      "titulo": titulo, "texto": text, "nota": str(note_path), "linha": ln})
    return items


LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)|(?<![(\[])\b(https?://[^\s)>\]]+)")


def fontes_da_nota(note_path: Path) -> list[dict]:
    """Links da seção '## 📺 Fontes' de uma nota de fase."""
    if not note_path.exists():
        return []
    text, out, seen = note_path.read_text(encoding="utf-8"), [], set()
    m = re.search(r"^##[^\n]*Fontes[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    for lk in LINK_RE.finditer(m.group(1) if m else ""):
        url = lk.group(2) or lk.group(3)
        if url in seen:
            continue
        seen.add(url)
        if lk.group(1) and not re.match(r"^[\w.-]+\.[a-z]{2,}(/|$)", lk.group(1)):
            titulo = lk.group(1)
        else:  # link solto ou texto = endereço: usa o trecho em negrito da mesma linha, se houver
            linha = text[text.rfind("\n", 0, text.find(url)) + 1:text.find(url)]
            b = BOLD_RE.search(linha)
            titulo = b.group(1) if b else urllib.parse.urlparse(url).netloc
        out.append({"titulo": titulo.strip(" —-"), "url": url})
    return out


def materia_items(t: dict, mat: dict) -> list[dict]:
    nota = mat.get("nota")
    if not nota:
        return []
    path = (t["_dir"] / nota).with_suffix(".md")
    pats = mat.get("itens") or ["*"]
    return [i for i in parse_note_items(path) if any(fnmatch.fnmatchcase(i["id"], p) for p in pats)]


# ---------------------------------------------------------------- provas
def _frontmatter(text: str) -> dict:
    m = FRONT_RE.match(text)
    if not m:
        return {}
    try:
        return yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return {}


def _as_list(v) -> list[str]:
    if v is None:
        return []
    if isinstance(v, (list, tuple)):
        return [str(x).strip() for x in v]
    return [s.strip() for s in str(v).split(",")]


def index_notas(cfg) -> dict[str, list[dict]]:
    """drop id -> notas do usuário que declaram `drops: [...]`."""
    vault, out = cfg["vault_path"], {}
    excl = [vault / e for e in cfg["excluir_notas"]]
    for p in vault.rglob("*.md"):
        if any(p.is_relative_to(e) for e in excl):
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if "drops" not in text[:2000]:
            continue
        fm = _frontmatter(text)
        ids = _as_list(fm.get("drops"))
        if not ids:
            continue
        body = FRONT_RE.sub("", text, count=1)
        info = {
            "caminho": str(p.relative_to(vault)),
            "palavras": len(re.findall(r"\w+", body)),
            "desenho": bool(DRAW_RE.search(body)),
            "anki_ids": [int(x) for x in ANKI_ID_RE.findall(body)],
            "cards_sem_sync": max(0, sum(1 for l in body.splitlines() if l.strip() == "START") - len(ANKI_ID_RE.findall(body))),
            "mtime": p.stat().st_mtime,
        }
        for i in ids:
            out.setdefault(i, []).append(info)
    return out


def index_codigo(cfg) -> dict[str, list[dict]]:
    """drop id -> arquivos de código cujo nome começa com o id (ex.: 0.1-numpy.ipynb) ou com '# drop: ID'."""
    out = {}
    for root in cfg["codigo"]:
        root = Path(root).expanduser()
        if not root.exists():
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                p = Path(dirpath) / fn
                if p.suffix.lower() not in CODE_EXT:
                    continue
                ids = set()
                m = re.match(r"^([0-9A-Za-z]+(?:\.[0-9A-Za-z]+)*)[-_ ]", fn)
                if m:
                    ids.add(m.group(1))
                try:
                    head = p.read_text(encoding="utf-8", errors="ignore")[:3000]
                except OSError:
                    continue
                ids.update(re.findall(r"drops?:\s*([0-9A-Za-z.]+)", head))
                if not ids:
                    continue
                celulas = 0
                if p.suffix == ".ipynb":
                    try:
                        nb = json.loads(p.read_text(encoding="utf-8"))
                        celulas = sum(1 for c in nb.get("cells", []) if c.get("cell_type") == "code" and c.get("outputs"))
                    except (json.JSONDecodeError, OSError):
                        pass
                info = {"caminho": str(p), "celulas_rodadas": celulas, "mtime": p.stat().st_mtime}
                for i in ids:
                    out.setdefault(i, []).append(info)
    return out


def anki_stats(cfg, nids: set[int]) -> dict[int, dict]:
    """note id -> {cards, ivl_max, reps, lapses, ultima_revisao}. Lê uma CÓPIA da coleção."""
    col = Path(cfg["anki"]).expanduser()
    if not nids or not col.exists():
        return {}
    with tempfile.TemporaryDirectory() as td:
        dst = Path(td) / "c.anki2"
        shutil.copy2(col, dst)
        for ext in ("-wal", "-shm"):
            if Path(str(col) + ext).exists():
                shutil.copy2(str(col) + ext, str(dst) + ext)
        con = sqlite3.connect(f"file:{dst}?mode=ro", uri=True)
        q = ",".join("?" * len(nids))
        rows = con.execute(f"select id, nid, ivl, reps, lapses from cards where nid in ({q})", list(nids)).fetchall()
        cids = [r[0] for r in rows]
        last = {}
        if cids:
            q2 = ",".join("?" * len(cids))
            last = dict(con.execute(f"select cid, max(id) from revlog where cid in ({q2}) group by cid", cids).fetchall())
        con.close()
    out = {}
    for cid, nid, ivl, reps, lapses in rows:
        s = out.setdefault(nid, {"cards": 0, "ivl_max": 0, "reps": 0, "lapses": 0, "ultima_revisao": None})
        s["cards"] += 1
        s["ivl_max"] = max(s["ivl_max"], ivl)
        s["reps"] += reps
        s["lapses"] += lapses
        if cid in last:
            ts = last[cid] / 1000
            s["ultima_revisao"] = max(s["ultima_revisao"] or 0, ts)
    return out


def build_state(cfg, t: dict, notas=None, codigo=None) -> dict:
    prova = {**DEFAULT_PROVA, **(t.get("prova") or {})}
    notas = notas if notas is not None else index_notas(cfg)
    codigo = codigo if codigo is not None else index_codigo(cfg)
    all_items = []
    for mod in t.get("modulos", []):
        for mat in mod.get("materias", []):
            mat["_itens"] = materia_items(t, mat)
            all_items += mat["_itens"]
    nids = {n for i in all_items for nt in notas.get(i["id"], []) for n in nt["anki_ids"]}
    anki = anki_stats(cfg, nids)
    agora = time.time()

    def prova_item(i):
        ns, cs = notas.get(i["id"], []), codigo.get(i["id"], [])
        ids = [n for nt in ns for n in nt["anki_ids"]]
        st = [anki[n] for n in ids if n in anki]
        rev = max([s["ultima_revisao"] or 0 for s in st], default=0)
        ev = {
            "feito": i["feito"],
            "nota": any(n["palavras"] >= prova["min_palavras_nota"] for n in ns),
            "desenho": any(n["desenho"] for n in ns),
            "codigo": bool(cs),
            "cards": sum(s["cards"] for s in st),
            "cards_sem_sync": sum(n["cards_sem_sync"] for n in ns),
            "revisando": bool(rev) and (agora - rev) < prova["dias_revisando"] * 86400,
            "fixado": any(s["ivl_max"] >= prova["ivl_fixado"] for s in st),
            "lapses": sum(s["lapses"] for s in st),
            "ultima_revisao": dt.datetime.fromtimestamp(rev).isoformat(timespec="minutes") if rev else None,
        }
        score = (prova["feito"] * ev["feito"] + prova["nota"] * ev["nota"] + prova["desenho"] * ev["desenho"]
                 + prova["codigo"] * ev["codigo"] + prova["cards"] * (ev["cards"] > 0)
                 + prova["fixado"] * (ev["fixado"] or ev["revisando"]))
        return {**ev, "score": score,
                "notas": [{"caminho": n["caminho"], "palavras": n["palavras"]} for n in ns],
                "arquivos": [c["caminho"] for c in cs]}

    done = {}
    for mod in t.get("modulos", []):
        for mat in mod.get("materias", []):
            its = mat["_itens"]
            for i in its:
                i["prova"] = prova_item(i)
            chef = [i for i in its if i["tipo"] == "chefao"]
            alvo = chef or its
            done[mat["codigo"]] = bool(alvo) and all(i["feito"] for i in alvo)

    matricula = set(t.get("matricula") or [])
    hoje = DIAS[dt.date.today().weekday()]
    peso_hoje = (t.get("rodizio") or {}).get(hoje)
    modulos = []
    for mod in t.get("modulos", []):
        mats = []
        for mat in mod.get("materias", []):
            its = mat["_itens"]
            feitos = [i for i in its if i["feito"]]
            req = mat.get("requer") or []
            if done[mat["codigo"]]:
                status = "concluida"
            elif mat["codigo"] in matricula:
                status = "cursando"
            elif all(done.get(r) for r in req):
                status = "disponivel"
            else:
                status = "trancada"
            prox = next((i for i in its if not i["feito"]), None)
            mats.append({
                "fontes_links": fontes_da_nota((t["_dir"] / mat["nota"]).with_suffix(".md")) if mat.get("nota") else [],
                "codigo": mat["codigo"], "nome": mat.get("nome", mat["codigo"]), "emoji": mat.get("emoji", "📘"),
                "peso": mat.get("peso", "media"), "fonte": mat.get("fonte", ""), "requer": req,
                "nota": str((t["_dir"] / mat["nota"]).with_suffix(".md").relative_to(cfg["vault_path"])) if mat.get("nota") else None,
                "status": status, "total": len(its), "feitos": len(feitos),
                "prova_media": round(sum(i["prova"]["score"] for i in feitos) / len(feitos)) if feitos else None,
                "proximo": {"id": prox["id"], "titulo": prox["titulo"]} if prox else None,
                "itens": [{k: v for k, v in i.items() if k not in ("nota", "linha", "texto")} for i in its],
            })
        modulos.append({"nome": mod.get("nome", ""), "materias": mats})
    hoje_mats = [m for mod in modulos for m in mod["materias"] if m["status"] == "cursando" and m["peso"] == peso_hoje]
    todas = [m for mod in modulos for m in mod["materias"]]
    feitos = [i for m in todas for i in m["itens"] if i["feito"]]
    resumo = {
        "materias": len(todas), "concluidas": sum(m["status"] == "concluida" for m in todas),
        "cursando": [m["nome"] for m in todas if m["status"] == "cursando"],
        "itens": sum(m["total"] for m in todas), "feitos": len(feitos),
        "prova_media": round(sum(i["prova"]["score"] for i in feitos) / len(feitos)) if feitos else None,
    }
    return {
        "resumo": resumo,
        "id": t.get("id"), "nome": t.get("nome"), "meta": t.get("meta", ""), "vault_nome": cfg["vault_nome"],
        "hoje": {"dia": hoje, "peso": peso_hoje, "materias": [{"codigo": m["codigo"], "nome": m["nome"], "proximo": m["proximo"]} for m in hoje_mats]},
        "links": t.get("links", {}), "modulos": modulos,
        "gerado_em": dt.datetime.now().isoformat(timespec="seconds"),
    }


def all_states(cfg) -> list[dict]:
    notas, codigo = index_notas(cfg), index_codigo(cfg)
    return [build_state(cfg, load_trilha(p), notas, codigo) for p in find_trilhas(cfg)]


# ---------------------------------------------------------------- marcar itens
def set_tick(cfg, t: dict, iid: str, feito: bool) -> str:
    for mod in t.get("modulos", []):
        for mat in mod.get("materias", []):
            for i in materia_items(t, mat):
                if i["id"] != iid:
                    continue
                path = Path(i["nota"]).resolve()
                if not path.is_relative_to(cfg["zona_path"].resolve()):
                    sys.exit("Recusado: a nota não está na zona da IA.")
                lines = path.read_text(encoding="utf-8").split("\n")
                old = lines[i["linha"]]
                lines[i["linha"]] = re.sub(r"- \[[ xX]\]", "- [x]" if feito else "- [ ]", old, count=1)
                path.write_text("\n".join(lines), encoding="utf-8")
                if feito:
                    tutor.registrar("tick", item=iid, materia=mat.get("nome", ""))
                    tutor.encerrar("tick", iid)
                return f"{'✅ marcado' if feito else '↩️ desmarcado'}: {iid} — {i['titulo'][:70]}"
    sys.exit(f"Item '{iid}' não encontrado na trilha '{t.get('id')}'.")


# ---------------------------------------------------------------- integração com o desktop
APPS = {  # classe da janela (Hyprland) -> nome amigável
    "md.obsidian.Obsidian": "Obsidian", "obsidian": "Obsidian",
    "com.microsoft.VSCode": "VS Code", "code": "VS Code", "Code": "VS Code",
    "anki": "Anki", "brave-browser": "Brave", "chromium": "Chromium", "firefox": "Firefox",
    "org.telegram.desktop": "Telegram",
}
STOP = set("para com sem uma uns umas dos das que por pelo pela the and you your from into seu sua como cada mais "
           "faça veja ver fazer drop drops parte aula aulas vídeo video".split())


def _hypr_env() -> dict:
    env = dict(os.environ)
    if not env.get("HYPRLAND_INSTANCE_SIGNATURE"):
        base = Path(env.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")) / "hypr"
        if base.exists():
            sigs = sorted(base.iterdir(), key=lambda p: p.stat().st_mtime)
            if sigs:
                env["HYPRLAND_INSTANCE_SIGNATURE"] = sigs[-1].name
    return env


def janelas() -> list[dict]:
    """Janelas abertas relevantes (via hyprctl). Lista vazia se não estiver no Hyprland."""
    if not shutil.which("hyprctl"):
        return []
    try:
        out = subprocess.run(["hyprctl", "clients", "-j"], capture_output=True, text=True, timeout=2, env=_hypr_env()).stdout
        cs = json.loads(out or "[]")
    except (subprocess.SubprocessError, json.JSONDecodeError):
        return []
    res = []
    for c in cs:
        app = APPS.get(c.get("class", ""))
        if not app:
            continue
        titulo = c.get("title", "")
        detalhe = titulo
        if app == "Obsidian":
            detalhe = titulo.split(" - Obsidian")[0]
        elif app == "VS Code":
            partes = [p.strip() for p in titulo.replace(" - Visual Studio Code", "").split(" - ")]
            detalhe = " · ".join(partes)
        res.append({"app": app, "detalhe": detalhe[:80], "titulo": titulo})
    return res


def _run_detached(cmd: list[str]):
    if cmd and cmd[0] == "xdg-open" and sys.platform != "linux":  # macOS: open · Windows: start
        if sys.platform == "win32":
            os.startfile(cmd[1])  # type: ignore[attr-defined]
            return
        cmd = ["open", *cmd[1:]]
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, env=_hypr_env())


def _hypr(*args: str):
    """Roda hyprctl e devolve o JSON (com -j) ou None."""
    if not shutil.which("hyprctl"):
        return None
    try:
        out = subprocess.run(["hyprctl", *args], capture_output=True, text=True, timeout=3, env=_hypr_env()).stdout
    except subprocess.SubprocessError:
        return None
    if "-j" in args:
        try:
            return json.loads(out or "null")
        except json.JSONDecodeError:
            return None
    return out


def workspace_livre() -> int | None:
    """Menor área de trabalho (>= 1) sem nenhuma janela."""
    ws = _hypr("workspaces", "-j")
    if ws is None:
        return None
    ocupadas = {w["id"] for w in ws if w.get("windows", 0) > 0}
    n = 1
    while n in ocupadas:
        n += 1
    return n


def _janela(classes: tuple[str, ...], titulo_tem: str = ""):
    for c in _hypr("clients", "-j") or []:
        if c.get("class") in classes and titulo_tem in c.get("title", ""):
            return c
    return None


def _dispatch(lua: str, legado: list[str]) -> bool:
    """Hyprland 0.56+ (Omarchy) usa dispatchers em Lua; versões antigas, a sintaxe clássica."""
    out = _hypr("dispatch", lua) or ""
    if out.strip() == "ok":
        return True
    out = _hypr("dispatch", *legado) or ""
    return out.strip() == "ok"


def _ir_para(ws: int) -> bool:
    return _dispatch(f'hl.dsp.focus({{ workspace = "{ws}" }})', ["workspace", str(ws)])


def _levar(janela, ws: int) -> bool:
    if not janela:
        return False
    addr = janela["address"]
    return _dispatch(f'hl.dsp.window.move({{ workspace = "{ws}", follow = false, window = "address:{addr}" }})',
                     ["movetoworkspacesilent", f"{ws},address:{addr}"])


OBSIDIAN_CLS = ("md.obsidian.Obsidian", "obsidian")
VSCODE_CLS = ("com.microsoft.VSCode", "code", "Code")


def _janelas_de(classes: tuple[str, ...]) -> list[dict]:
    return [c for c in (_hypr("clients", "-j") or []) if c.get("class") in classes]


def _focar(janela) -> None:
    _hypr("dispatch", f'hl.dsp.focus({{ window = "address:{janela["address"]}" }})')


def _layout(msg: str) -> None:
    _hypr("dispatch", f'hl.dsp.layout("{msg}")')


def arrumar_obsidian(ws: int) -> None:
    """Obsidian como 1ª coluna da área, expandido (largura cheia) e com foco — modo rolagem."""
    for _ in range(8):
        obs = _janela(OBSIDIAN_CLS)
        if not obs or obs["workspace"]["id"] != ws:
            return
        _focar(obs)
        outras = [c for c in (_hypr("clients", "-j") or []) if c["workspace"]["id"] == ws and not c.get("floating")]
        if obs["at"][0] <= min(c["at"][0] for c in outras):
            break
        _layout("swapcol l")
        time.sleep(0.15)
    _layout("colresize 1.0")
    _layout("fit tobeg")


# ---------------------------------------------------------------- Obsidian por linha de comando (obsidian eval)
def obsidian_cmd() -> list[str] | None:
    """O /usr/bin/obsidian do Arch injeta as flags do user-flags.conf antes dos argumentos, e a CLI
    as lê como comando ("-disable-gpu" not found). Então chamamos o electron direto com o app.asar."""
    w = shutil.which("obsidian")
    if not w:
        return None
    try:
        txt = Path(w).read_text(errors="ignore")
    except OSError:
        return [w]
    mm = re.search(r"exec\s+(\S+)\s+(\S+app\.asar)", txt)
    if mm and shutil.which(mm.group(1)) and Path(mm.group(2)).exists():
        return [shutil.which(mm.group(1)), mm.group(2)]
    return [w]


def obsidian_cli(js: str, timeout=120) -> tuple[bool, str]:
    """Roda JS no Obsidian aberto (CLI oficial, 1.12+). Falso se a CLI estiver desligada."""
    cmd = obsidian_cmd()
    if not cmd:
        return False, "obsidian não encontrado"
    try:
        r = subprocess.run([*cmd, "eval", "code=" + js], capture_output=True, text=True,
                           timeout=timeout, env=_hypr_env())
    except subprocess.SubprocessError as e:
        return False, str(e)
    out = (r.stdout + r.stderr).strip()
    return ("not enabled" not in out and "Error" not in out[:200]), out


def cli_ligada() -> bool:
    ok, out = obsidian_cli("'pong'", timeout=15)
    return ok and "pong" in out


JS_AULA = """(async () => {
  const W = app.workspace, V = app.vault, AULA = %(aula)s, PAG = %(pag)s, MSG = %(msg)s;
  const esperar = ms => new Promise(r => setTimeout(r, ms));
  for (let k = 0; k < 40 && !V.getAbstractFileByPath(AULA); k++) await esperar(250);
  const raiz = []; W.iterateRootLeaves(l => raiz.push(l));
  const caminho = l => { const st = l.getViewState(); return st && st.state ? st.state.file || null : null; };
  let main = raiz.find(l => caminho(l) === AULA) || W.getMostRecentLeaf(W.rootSplit) || W.getLeaf(false);
  raiz.filter(l => l !== main && caminho(l) === AULA).forEach(l => l.detach());
  await main.openFile(V.getAbstractFileByPath(AULA));
  W.setActiveLeaf(main, { focus: true });
  if (PAG) {
    let f = V.getAbstractFileByPath(PAG);
    for (let k = 0; k < 20 && !f; k++) { await esperar(250); f = V.getAbstractFileByPath(PAG); }
    const iguais = []; W.iterateRootLeaves(l => { if (l !== main && caminho(l) === PAG) iguais.push(l); });
    iguais.slice(1).forEach(l => l.detach());
    if (!iguais.length && f) { const pl = W.createLeafBySplit(main, 'vertical'); await pl.openFile(f); }
    W.setActiveLeaf(main, { focus: true });
  }
  const p = app.plugins.plugins.copilot; if (!p) return 'sem copilot';
  const m = p.agentSessionManager; if (!m) return 'copilot sem chat';
  await p.newAgentChat();
  let s = m.getActiveSession();
  for (let k = 0; k < 240 && (!s || s.getStatus() === 'starting'); k++) { await esperar(250); s = m.getActiveSession(); }
  try { if (s && s.getState().mode.current !== 'auto') await s.setMode('auto'); } catch (e) {}
  const ui = m.getActiveChatUIState();
  if (!ui) return 'chat não abriu';
  ui.sendMessage(MSG);
  return 'aula iniciada';
})()"""


JS_FOCO = """(async () => {
  const W = app.workspace, MANTER = %(manter)s;
  const esperar = ms => new Promise(r => setTimeout(r, ms));
  const caminho = l => { const st = l.getViewState(); return st && st.state ? st.state.file || null : null; };
  const todas = () => { const a = []; W.iterateAllLeaves(l => { const r = l.getRoot(); if (r !== W.leftSplit && r !== W.rightSplit) a.push(l); }); return a; };
  for (let k = 0; k < 20 && !MANTER.every(p => todas().some(l => caminho(l) === p)); k++) await esperar(250);
  const ativa = W.getMostRecentLeaf(W.rootSplit);
  const fica = new Map();
  todas().sort((a, b) => (b.getRoot() === W.rootSplit) - (a.getRoot() === W.rootSplit))
    .forEach(l => { const c = caminho(l); if (MANTER.includes(c) && !fica.has(c)) fica.set(c, l); });
  if (!fica.size) return 'foco: nada da sessão aberto, não fechei nada';
  const manter = new Set(fica.values());
  const fora = todas().filter(l => !manter.has(l) && !l.pinned);
  fora.forEach(l => l.detach());
  const foco = fica.get(MANTER[0]) || ativa;
  if (foco) W.setActiveLeaf(foco, { focus: true });
  return 'foco: ' + fora.length + ' aba(s) fechada(s)';
})()"""


def focar_obsidian(cfg, *caminhos: str | None) -> tuple[bool, str]:
    """Deixa no Obsidian só as notas da sessão: fecha as outras abas da área principal e as janelas pop-out."""
    manter = [c for c in caminhos if c]
    if not manter or not cfg.get("foco_obsidian", True):
        return False, "foco desligado"
    return obsidian_cli(" ".join((JS_FOCO % {"manter": json.dumps(manter)}).split()), timeout=30)


def abrir_aula_no_obsidian(cfg, aula: Path, pag_rel: str | None, msg: str) -> tuple[bool, str]:
    js = JS_AULA % {"aula": json.dumps(str(aula.relative_to(cfg["vault_path"]))),
                    "pag": json.dumps(pag_rel), "msg": json.dumps(msg)}
    return obsidian_cli(" ".join(js.split()))


def sessao(cfg, data: dict) -> str:
    """Sessão inteira numa área vazia, em modo rolagem: Obsidian expandido na 1ª coluna com a aula aberta
    e o professor (Copilot) já falando; notebook e fonte nas colunas seguintes."""
    t = pick_trilha(cfg, data.get("trilha"))
    _, m, i = achar_item(cfg, t, str(data.get("id")))
    if not i:
        return "item não encontrado"
    tutor.iniciar(t.get("id"), i["id"], m["nome"], i["titulo"])
    feitos = ["⏱️ cronômetro ligado"]
    ws = workspace_livre()
    if ws is not None:
        feitos.append(f"🖥️ área de trabalho {ws}" if _ir_para(ws) else "⚠️ não consegui trocar de área de trabalho")
        if _hypr("eval", f'o.workspace_mode({{ workspace = "{ws}", mode = "scrolling" }})') is not None:
            if shutil.which("omarchy-shell"):  # a barra mostra o layout da área
                _run_detached(["omarchy-shell", "-q", "omarchy.workspaces", "refresh"])

    pag = data.get("pagina") or {}
    url = str(data.get("fonte") or "")
    url = url if re.match(r"^https?://", url) else ""
    pag_rel = None
    if pag.get("tipo") == "nova":
        pag_rel = caderno_rel(cfg, t, i)
    elif pag.get("tipo") in ("abrir", "enriquecer"):
        rel = str(pag.get("caminho", ""))
        pp = (cfg["vault_path"] / rel).resolve()
        if pp.is_relative_to(cfg["vault_path"].resolve()) and pp.exists():
            pag_rel = rel

    zettel = str(data.get("zettel") or "") or None
    if zettel and not (eh_zettel(cfg, zettel) and (cfg["vault_path"] / zettel).exists()):
        zettel = None
    aula = gerar_aula(cfg, t, m, i, pag_rel, url or None, zettel) if data.get("aula") else None
    if aula:
        preparar_aula(cfg, t, m, i, aula)

    # 1) Obsidian primeiro: puxa TODAS as janelas dele para esta área (é uma instância só; pop-outs vêm junto)
    if aula or pag_rel:
        obs = _janelas_de(OBSIDIAN_CLS)
        for w in obs:
            if ws:
                _levar(w, ws)
        if not obs:  # fechado: abre já na nota da aula (ou na página) e espera a janela
            alvo = str(aula.relative_to(cfg["vault_path"])) if aula else pag_rel
            _run_detached(["xdg-open", obsidian_uri(cfg, "open", alvo)])
            for _ in range(60):
                if _janela(OBSIDIAN_CLS):
                    break
                time.sleep(0.5)
            time.sleep(2.5)  # deixa os plugins (Copilot) subirem
        if ws:
            arrumar_obsidian(ws)
        if pag.get("tipo") == "nova" and pag_rel and not (cfg["vault_path"] / pag_rel).exists():
            # o Obsidian cria o caderno, a pedido dele (clique), só com o esqueleto (ao lado da aula)
            criar_caderno(cfg, pag_rel, pagina_nova_conteudo(i, m, str(aula) if aula else None))

    # 2) notebook e fonte abrem como colunas à direita
    if data.get("notebook"):
        nb = notebook_path(cfg, t, m, i)
        if not nb.exists():
            criar_notebook(nb, t, m, i)
        root = str(Path(cfg["codigo"][0]).expanduser())
        aberta = _janela(VSCODE_CLS, Path(root).name)
        if aberta and ws:
            _levar(aberta, ws)
        _run_detached(["code", "-r", str(nb)] if aberta else ["code", "-n", root, str(nb)])
        feitos.append("💻 notebook")
    if url:
        _run_detached(["brave", "--new-window", url] if shutil.which("brave") else ["xdg-open", url])
        feitos.append("📺 fonte")

    # 3) professor já falando: nota da aula aberta (sem abas repetidas) + chat novo enviado sozinho
    msg = prompt_aula(cfg, i, m, aula, pag_rel, zettel) if aula else None
    cli = bool(aula) and cli_ligada()
    foco = cfg.get("foco_obsidian", True) and bool(aula or pag_rel) and (cli or cli_ligada())

    def finalizar():
        if cli:
            abrir_aula_no_obsidian(cfg, aula, pag_rel, msg)
        if foco:
            focar_obsidian(cfg, str(aula.relative_to(cfg["vault_path"])) if aula else None, pag_rel)
        for espera in (2.5, 4.0):  # VS Code e Brave roubam o foco ao abrir
            time.sleep(espera)
            if ws:
                arrumar_obsidian(ws)

    import threading
    threading.Thread(target=finalizar, daemon=True).start()

    if foco:
        feitos.append("🎯 Obsidian só com o que é da sessão")
    if aula and cli:
        feitos.append("🧑‍🏫 aula aberta e o professor já está começando no Copilot")
    elif aula:
        if pag_rel:
            _run_detached(["xdg-open", obsidian_uri(cfg, "open", pag_rel)])
        _run_detached(["xdg-open", obsidian_uri(cfg, "open", str(aula.relative_to(cfg["vault_path"])))])
        if shutil.which("wl-copy"):
            subprocess.run(["wl-copy"], input=msg, text=True, env=_hypr_env(), timeout=3)
        feitos.append("📋 mensagem copiada — no Copilot: Ctrl+V e Enter (ligue a CLI do Obsidian para isso ser automático)")
    elif pag_rel:
        _run_detached(["xdg-open", obsidian_uri(cfg, "open", pag_rel)])
        feitos.append("📝 " + Path(pag_rel).stem)
    return " · ".join(feitos) or "nada para abrir"


def criar_caderno(cfg, rel: str, conteudo: str) -> None:
    """Quem cria é o próprio Obsidian (a pedido dele): pela CLI cria a pasta se faltar; senão, pelo link obsidian://new."""
    js = ("(async () => { const P = %s, C = %s, V = app.vault; const d = P.split('/').slice(0, -1).join('/');"
          " if (d && !V.getAbstractFileByPath(d)) await V.createFolder(d);"
          " if (!V.getAbstractFileByPath(P)) await V.create(P, C); return 'ok'; })()") % (json.dumps(rel), json.dumps(conteudo))
    ok, out = obsidian_cli(js, timeout=20) if _janela(OBSIDIAN_CLS) else (False, "")
    if not (ok and "ok" in out):
        _run_detached(["xdg-open", obsidian_uri(cfg, "new", rel, conteudo, "split")])
    time.sleep(1.0)


def obsidian_uri(cfg, acao: str, caminho: str, content: str | None = None, pane: str | None = None) -> str:
    q = {"vault": cfg["vault_nome"], "file": caminho.removesuffix(".md")}
    if content is not None:
        q["content"] = content
    if pane:
        q["paneType"] = pane
    return f"obsidian://{acao}?" + urllib.parse.urlencode(q, quote_via=urllib.parse.quote)


def _limpa(texto: str) -> str:
    texto = re.sub(r"[`*_]", "", texto)
    texto = re.sub(r"[^\w\s:,.()+/-]", " ", texto)
    return re.sub(r"\s+", " ", texto).strip(" :,-")


def conceito(item: dict) -> str:
    """Parte 'o que ver' do item, sem emojis — vira nome de página nova."""
    base = item["titulo"].split("→")[0]
    base = re.sub(r"^\s*[^\w(]*", "", base)
    return _limpa(base).replace(":", " -")[:70] or item["id"]


def sugerir_notas(cfg, item: dict, materia: dict, limite=5) -> list[dict]:
    """Notas dele (fora da zona da IA) cujo TÍTULO tem palavras do ITEM — candidatas a enriquecer.
    Palavras do nome da matéria só desempatam (sozinhas, "Estatística" casava com qualquer nota de estatística).
    Notas-esboço (< 40 palavras, ex.: "Ler depois") ficam de fora. `forte` = 2+ palavras do item no título,
    ou o nome da nota é só o assunto do drop ("Numpy")."""
    achar = lambda s: {w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ0-9]{4,}", s)} - STOP
    do_item, da_mat = achar(item["titulo"].split("→")[0]), achar(materia.get("nome", ""))
    da_mat -= do_item
    if not do_item:
        return []
    vault = cfg["vault_path"]
    excl = [vault / e for e in cfg["excluir_notas"]]
    cand = []
    for p in vault.rglob("*.md"):
        if any(p.is_relative_to(e) for e in excl):
            continue
        nome = p.stem.lower()
        n_item = sum(1 for w in do_item if w in nome)
        if not n_item:
            continue
        try:
            if len(p.read_text(encoding="utf-8", errors="ignore").split()) < 40:
                continue
        except OSError:
            continue
        score = 2 * n_item + sum(1 for w in da_mat if w in nome)
        do_nome = achar(p.stem)  # "Numpy", "pandas": o nome inteiro da nota é o assunto do drop
        forte = n_item >= 2 or (bool(do_nome) and do_nome <= do_item)
        cand.append((score + 3 * forte, -len(p.stem), str(p.relative_to(vault)), forte))
    cand.sort(reverse=True)
    return [{"caminho": c[2], "score": c[0], "forte": c[3]} for c in cand[:limite]]


def _slug(s: str) -> str:
    s = re.sub(r"[^\w\s-]", "", _limpa(s).lower())
    return re.sub(r"[\s_-]+", "-", s).strip("-")[:40].strip("-") or "drop"


def notebook_path(cfg, t: dict, materia: dict, item: dict) -> Path:
    root = Path(cfg["codigo"][0]).expanduser()
    return root / "notebooks" / f"{t.get('id')}-{_slug(materia['nome'])}" / f"{item['id']}-{_slug(conceito(item))}.ipynb"


def criar_notebook(path: Path, t: dict, materia: dict, item: dict):
    desafio = item["titulo"].split("→", 1)[1].strip() if "→" in item["titulo"] else "(descreva o que vai fazer)"
    md = (f"# {item['id']} — {conceito(item)}\n\n**Matéria:** {materia['nome']}  \n**Desafio:** {desafio}\n\n"
          "1. 🔮 **Prever:** escreva seu palpite numa célula abaixo antes de pesquisar.\n"
          "2. 🧗 **Tentar (5 min):** sem consulta.\n3. ⌨️ **Copiar** os exemplos da fonte digitando.\n"
          "4. 🔧 **Hackear:** mude algo e veja o que acontece.")
    nb = {"cells": [
        {"cell_type": "markdown", "metadata": {}, "source": md.splitlines(keepends=True)},
        {"cell_type": "markdown", "metadata": {}, "source": ["## 🔮 Meu palpite\n"]},
        {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": ["# 🧗 tentativa sem consulta\n"]},
        {"cell_type": "markdown", "metadata": {}, "source": ["## ⌨️ Copiando a fonte\n"]},
        {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": []},
        {"cell_type": "markdown", "metadata": {}, "source": ["## 🔧 Hackeando\n"]},
        {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": []},
    ], "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                    "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")


def caderno_rel(cfg, t: dict, item: dict) -> str:
    """Caderno de aula: rascunho DELE durante a aula, fora do Zettelkasten (que é a wikipédia pessoal, só nota permanente)."""
    nome = re.sub(r'[\\/#^|\[\]:]', "-", conceito(item))
    pasta = re.sub(r'[\\/#^|\[\]:]', "-", str(t.get("nome") or t.get("id") or "Trilha"))
    return f"{cfg.get('pasta_caderno', '100 Ensino/Cadernos')}/{pasta}/Caderno {item['id']} - {nome}.md"


def eh_zettel(cfg, rel: str) -> bool:
    return rel.startswith(cfg.get("pasta_zettel", "000 Zettelkasten").rstrip("/") + "/")


def pagina_nova_conteudo(item: dict, materia: dict, aula: str | None = None) -> str:
    aula_txt = f" · roteiro: [[{Path(aula).stem}]]" if aula else ""
    return (f"---\ndrops: [\"{item['id']}\"]\ntipo: caderno\n---\n# Caderno {item['id']} — {conceito(item)}\n\n"
            f"> Matéria: {materia['nome']} · drop {item['id']}{aula_txt}\n"
            "> Rascunho da aula: escreva aqui à vontade. O que for permanente vai, no fim, para o Zettelkasten.\n\n"
            "## 🔮 Meu palpite\n\n\n## 📝 O que vale anotar\n\n\n## ✏️ Desenho / foto do caderno\n\n\n"
            "## 🗃️ Fixei no Zettelkasten\n- [[ ]]\n\n## 🃏 Cards\n\n")


def aula_path(cfg, t: dict, item: dict) -> Path:
    nome = re.sub(r'[\\/#^|\[\]:]', "-", conceito(item))
    return t["_dir"] / "Aulas" / f"Aula {item['id']} - {nome}.md"


def gerar_aula(cfg, t: dict, m: dict, i: dict, pagina_rel: str | None, fonte: str | None,
               zettel: str | None = None) -> Path:
    """Roteiro da aula (nota da IA, em 900 IA/). O Claude do Copilot conduz a partir dela."""
    path = aula_path(cfg, t, i)
    itens = m["itens"]
    pos = next((k for k, x in enumerate(itens) if x["id"] == i["id"]), 0)
    prox = next((x for x in itens[pos + 1:] if x["tipo"] != "chefao"), None)
    chefe = next((x for x in itens[pos:] if x["tipo"] == "chefao"), None)
    o_que, desafio = (i["titulo"].split("→", 1) + [""])[:2]
    nb = notebook_path(cfg, t, m, i)
    fontes = [f["url"] for f in m.get("fontes_links", [])]
    fonte_txt = next((f"[{f['titulo']}]({f['url']})" for f in m.get("fontes_links", []) if f["url"] == fonte),
                     f"[busca no YouTube]({fonte})" if fonte else "a fonte da matéria")
    pag_txt = f"[[{Path(pagina_rel or caderno_rel(cfg, t, i)).stem}]]"
    zk = cfg.get("pasta_zettel", "000 Zettelkasten")
    zettel_txt = (f"enriqueça [[{Path(zettel).stem}]]" if zettel and (cfg["vault_path"] / zettel).exists()
                  else f"uma nota permanente nova em `{zk}/` (ou enriqueça uma antiga; o professor procura qual)")
    nota_mat = f"[[{Path(m['nota']).stem}]]" if m.get("nota") else m["nome"]
    y = lambda v: json.dumps(v, ensure_ascii=False)
    lousa_url = lousa.url(cfg, lousa.slug_item(t, i["id"]))
    chefe_txt = f"\n> 🐉 Chefão que esta aula prepara: **{chefe['id']}** {chefe['titulo']}" if chefe else ""
    txt = f"""---
autor: ia
cssclasses: [ia]
fontes: {y(fontes)}
tags: [ia, aula]
trilha: {y(t.get('id'))}
materia: {y(m['nome'])}
drop: {y(i['id'])}
---
# 🧑‍🏫 Aula {i['id']} — {conceito(i)}

> [!info] Você está aqui
> **{m.get('emoji', '')} {m['nome']}** · drop {pos + 1} de {len(itens)} · feitos: {m['feitos']}
> Material da matéria: {nota_mat} · Grade: [[03 Grade]] · Diário: [[02 Painel]]
> Depois desta: {f"**{prox['id']}** {prox['titulo']}" if prox else "fim da matéria"}{chefe_txt}

## 🎯 Objetivo
**Ver:** {o_que.strip()}
**Fazer:** {desafio.strip() or "(o professor propõe um mini-desafio)"}

## 🗺️ Roteiro (~30 min) — o professor conduz, uma etapa por vez
> Cada etapa diz **onde** anotar: 📖 só ler/ouvir · ✍️ caderno · ⌨️ Obsidian · 💻 notebook · 🧠 de cabeça · ☕ respiro
- [ ] 🔮 **Prever** (2 min) · 🧠 responder ao professor *antes* de ver qualquer coisa
- [ ] 🧗 **Tentar** (5 min) · 💻 primeira tentativa no notebook, sem consulta — errar faz parte
- [ ] 📺 **Ver** (≤ 15 min) · 📖 só assistir, sem anotar (pause e volte à vontade): {fonte_txt}
- [ ] 📜 **Lousa** (~10 min) · ✍️⌨️💻 copiar do quadro: [abrir a lousa]({lousa_url}) — esquemas no caderno, LaTeX e lacunas na página, código no notebook
- [ ] ☕ **Respiro** (2 min) · olhos fechados, sem tela
- [ ] 🔧 **Hackear** · 💻 mudar algo e prever o que acontece
- [ ] 🗣️ **Explicar** · 🧠 com suas palavras para o professor; ele critica
- [ ] 📝 **Caderno** · ⌨️ o professor diz *o que vale anotar* (3–5 tópicos); você escreve com suas palavras em {pag_txt} e ele lê e aponta lacunas
- [ ] 🗃️ **Fixar no Zettelkasten** · ⌨️ você escreve a ideia permanente (curta, atômica, com links e `drops: ["{i['id']}"]`): {zettel_txt}
- [ ] 🃏 **Cards** · ⌨️ 2–3 perguntas suas no Anki, saídas da nota do Zettelkasten
- [ ] ✅ **Fechar**: `/Fechar drop` no Copilot

## 🧰 Materiais
- Notebook: `{nb.relative_to(Path(cfg['codigo'][0]).expanduser()) if nb.is_relative_to(Path(cfg['codigo'][0]).expanduser()) else nb}` (VS Code)
- Fonte: {fonte_txt}
- Lousa: {lousa_url} (o app `trilha` precisa estar aberto)
- Seu caderno (rascunho da aula): {pag_txt}
- Zettelkasten (no fim): {zettel_txt}

<!--BLOCO-->

> [!note]- Para o professor (Claude no Copilot)
> Você é o professor desta aula e **conduz**: ele é o aluno e não deveria precisar decidir o próximo passo.
> Siga a skill `trilha-ml`. Abra com 2 linhas de contexto (por que isto importa para a meta dele) e a pergunta 🔮.
> Use o material da seção "Aula preparada" (perguntas, desafio, hacks, desenho, cards) e avance pelo roteiro **uma etapa por vez**, esperando a resposta dele. Ao fim de cada etapa, diga qual é a próxima **e onde ele anota** (📖 ✍️ ⌨️ 💻 🧠 ☕, skill `lousa`).
> Durante o 📺 Ver ele só assiste; a cópia é depois, na 📜 Lousa. Se ele travar ou cansar, ofereça a cópia como pausa ativa.
> Dicas graduadas (1 → 2 → solução), nunca a resposta direto. Tom de conversa, exemplos concretos, celebre acertos.
> Ele programa no notebook e escreve; você não escreve por ele e **não cria nem edita arquivos** fora de `900 IA/`.
> **Dois lugares, papéis diferentes:** o caderno ({pag_txt}) é o rascunho da aula — você diz o que vale anotar (tópicos, nunca texto pronto) e lê o que ele escreveu.
> O `{zk}/` é a wikipédia pessoal dele: só nota permanente, escrita por ele no fim, uma ideia por nota. Antes de sugerir nota nova, procure lá uma antiga para enriquecer (cite [[Nome]]); nunca crie nota nova no Zettelkasten por ele.
> No fim, diga em 1 linha o que marcar.
"""
    bloco = PREP_PENDENTE
    if path.exists():
        antigo = path.read_text(encoding="utf-8")
        mm = re.search(re.escape(PREP_INI) + r"(.*?)" + re.escape(PREP_FIM), antigo, re.S)
        if mm:
            bloco = mm.group(1)
    txt = txt.replace("<!--BLOCO-->", PREP_INI + bloco + PREP_FIM)
    if PREP_PENDENTE not in txt:
        txt = txt.replace("tags: [ia, aula]", "tags: [ia, aula]\npreparada: true", 1)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(txt, encoding="utf-8")
    return path


# ---------------------------------------------------------------- aula preparada por um Claude
PREP_INI, PREP_FIM = "<!-- aula-preparada:inicio -->", "<!-- aula-preparada:fim -->"
PREP_PENDENTE = ("\n> [!example] ⏳ O professor está preparando esta aula\n"
                 "> Em 1–2 minutos aparece aqui o material: perguntas, desafio, hacks, desenho e cards.\n"
                 "> Pode começar pelo 🔮 Prever com o Copilot enquanto isso.\n")
_PREPARANDO: set[str] = set()


def claude_bin() -> str | None:
    if shutil.which("claude"):
        return shutil.which("claude")
    c = Path.home() / ".local/share/mise/installs/claude/latest/claude"
    return str(c) if c.exists() else None


def prompt_preparo(cfg, t: dict, m: dict, i: dict, aula: Path) -> str:
    zona = cfg["zona_ia"]
    rel = aula.relative_to(cfg["vault_path"])
    return f"""Você é o professor que PREPARA uma aula para o aluno{(" " + cfg["aluno"]) if cfg.get("aluno") else ""}. Não converse: devolva só o material em Markdown.

Leia antes (use as ferramentas de leitura):
- `{zona}/Copilot/skills/trilha-ml/SKILL.md` (protocolo do tutor) e `{zona}/Copilot/skills/sobre-mim/SKILL.md` (quem ele é, o que já sabe).
- `{zona}/Copilot/skills/aprender/referencias/metodo.md` (o método e as evidências).
- O roteiro da aula: `{rel}`.
- A nota da matéria: `{m.get('nota') or '(sem nota)'}` — procure o drop **{i['id']}** e as fontes.
- Busque em `{cfg.get('pasta_zettel', '000 Zettelkasten')}/` notas dele relacionadas ao tema (cite como [[Nome]]); diga qual enriquecer no fim (🗃️ Fixar).

Drop **{i['id']}** de "{m['nome']}": {i['titulo']}

Prepare o conteúdo concreto de CADA etapa do roteiro, curto, visual e prático (ele é impaciente com texto denso,
prefere exemplos concretos e desenho). Use exatamente estes títulos:

## 🧑‍🏫 Aula preparada
### 🔮 Prever
1–2 perguntas de previsão, respondíveis sem ver nada.
### 🧗 Tentar (5 min)
Um mini-desafio concreto, com dados de exemplo prontos (bloco de código só com os dados, nunca a solução).
### 📺 Ver
3 coisas para prestar atenção na fonte (com seção/trecho se souber).
### ⌨️ Copiar digitando
Quais exemplos digitar e por quê.
### 🔧 Hackear
3 mudanças para ele testar, cada uma com "preveja antes:".
### 🗣️ Explicar
2 perguntas para ele explicar com as próprias palavras.
### ✏️ Desenho sugerido
O que desenhar (descreva o esboço em palavras e, se ajudar, um diagrama Mermaid simples), ligando ao que ele já sabe.
### 🃏 Cards
3 FRENTES de pergunta (sem respostas — ele escreve). Não use marcadores START/END nem sintaxe do Obsidian_to_Anki.
### 🐉 Checagem
1 pergunta curta estilo chefão para saber se pode avançar.
> [!note]- Dicas graduadas (para o professor)
> Dica 1 → dica 2 → solução do desafio do 🧗 Tentar.

Regras: português do Brasil; cite notas dele como [[Nome]] e diga quando algo vem do seu conhecimento geral;
não escreva texto para ele colar nas notas dele; não edite nenhum arquivo — só responda com o Markdown."""


def preparar_aula(cfg, t: dict, m: dict, i: dict, aula: Path) -> str:
    """Pede a um Claude (CLI, em segundo plano) o conteúdo da aula e grava no bloco reservado da nota."""
    if PREP_PENDENTE not in aula.read_text(encoding="utf-8"):
        return "pronta"
    chave = str(aula)
    if chave in _PREPARANDO:
        return "preparando"
    cb = claude_bin()
    if not cb:
        return "sem claude"
    _PREPARANDO.add(chave)

    def run():
        try:
            out = subprocess.run([cb, "-p", prompt_preparo(cfg, t, m, i, aula), "--model", cfg.get("modelo_aula", "sonnet"),
                                  "--output-format", "text", "--allowedTools", "Read", "Grep", "Glob"],
                                 cwd=cfg["vault_path"], capture_output=True, text=True, timeout=900).stdout.strip()
            k = out.find("## 🧑‍🏫 Aula preparada")
            if k < 0:
                return
            corpo = re.sub(r"(?m)^(START|END)\s*$", "", out[k:]).strip()
            atual = aula.read_text(encoding="utf-8")
            if PREP_PENDENTE not in atual:
                return
            novo = atual.replace(PREP_INI + PREP_PENDENTE + PREP_FIM, PREP_INI + "\n" + corpo + "\n" + PREP_FIM)
            novo = novo.replace("tags: [ia, aula]", "tags: [ia, aula]\npreparada: true", 1)
            aula.write_text(novo, encoding="utf-8")
            if cfg.get("lousa_auto", True):
                gerar_lousa(cfg, t, m, i, aula)
        except (subprocess.SubprocessError, OSError):
            pass
        finally:
            _PREPARANDO.discard(chave)

    import threading
    threading.Thread(target=run, daemon=True).start()
    return "preparando"


def gerar_lousa(cfg, t: dict, m: dict, i: dict, aula: Path | None, forcar=False) -> Path | None:
    """Pede a um Claude (CLI) o JSON da lousa do drop; o motor renderiza em /lousa/<slug>. Bloqueante."""
    slug = lousa.slug_item(t, i["id"])
    if lousa.json_path(cfg, slug).exists() and not forcar:
        return lousa.json_path(cfg, slug)
    cb = claude_bin()
    if not cb:
        return None
    pag = caderno_rel(cfg, t, i)
    extras = {"materia": m["nome"], "drop": i["id"], "trilha": t.get("id")}
    return lousa.gerar(cfg, cb, lousa.prompt_gerar(cfg, t, m, i, aula, slug, pag), slug, extras,
                       cfg.get("modelo_lousa", cfg.get("modelo_aula", "sonnet")))


def cmd_lousa(cfg, t: dict, alvo: str, gerar: bool):
    if alvo.endswith(".json"):
        src = Path(alvo).expanduser().resolve()
        d = lousa.extrair_json(src.read_text(encoding="utf-8"))
        if not d:
            sys.exit("JSON inválido ou sem 'secoes'")
        slug = re.sub(r"[^\w.\-]", "-", src.stem)
        dst = lousa.json_path(cfg, slug)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src != dst:
            dst.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    else:
        _, m, i = achar_item(cfg, t, alvo)
        if not i:
            sys.exit(f"item {alvo} não encontrado")
        slug = lousa.slug_item(t, i["id"])
        if gerar or not lousa.json_path(cfg, slug).exists():
            print("🧑‍🏫 preparando a lousa com o Claude (1–3 min)…")
            aula = aula_path(cfg, t, i)
            if not gerar_lousa(cfg, t, m, i, aula if aula.exists() else None, forcar=True):
                sys.exit("não consegui gerar a lousa (claude ausente ou resposta sem JSON)")
    u = lousa.url(cfg, slug)
    if not porta_aberta(cfg["porta"]):
        subprocess.Popen([sys.executable, str(HERE / "trilha.py"), "serve"], stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
        time.sleep(1.0)
    print(u)
    _run_detached(["xdg-open", u])


def prompt_aula(cfg, item: dict, materia: dict, aula: Path | None, pagina_rel: str | None,
                zettel: str | None = None) -> str:
    ref = f" O roteiro está em [[{aula.stem}]]." if aula else ""
    pag = f" Meu caderno desta aula: [[{Path(pagina_rel).stem}]]." if pagina_rel else ""
    if zettel:
        pag += f" No fim vou fixar no Zettelkasten em [[{Path(zettel).stem}]]."
    return (f"Professor, vamos começar a aula do drop {item['id']} ({conceito(item)}) de {materia['nome']}.{ref}{pag} "
            "Conduza você, seguindo a skill trilha-ml: me dê o contexto em 2 linhas e já faça a pergunta 🔮 Prever. "
            "Uma etapa por vez; espere minha resposta e, ao fim de cada etapa, me diga a próxima.")


def achar_item(cfg, t: dict, iid: str):
    s = build_state(cfg, t)
    for mod in s["modulos"]:
        for m in mod["materias"]:
            for i in m["itens"]:
                if i["id"] == iid:
                    return s, m, i
    return s, None, None


def plano_estudo(cfg, t: dict, iid: str) -> dict:
    s, m, i = achar_item(cfg, t, iid)
    if not i:
        return {"erro": f"item {iid} não encontrado"}
    nb = notebook_path(cfg, t, m, i)
    q = _limpa(f"{m.get('fonte', '').split('·')[0]} {conceito(i)}")
    abertas = janelas()
    nota_aberta = next((j["detalhe"] for j in abertas if j["app"] == "Obsidian"), None)
    notas = [n["caminho"] for n in i["prova"]["notas"]]
    cad = caderno_rel(cfg, t, i)
    pagina = cad if (cfg["vault_path"] / cad).exists() else next((n for n in notas if not eh_zettel(cfg, n)), None)
    ja_fixou = [n["caminho"] for n in i["prova"]["notas"] if eh_zettel(cfg, n["caminho"]) and n["palavras"] >= 40]
    zettel = ([{"caminho": n, "forte": True, "ja_tem_drop": True} for n in ja_fixou]
              + [sg for sg in sugerir_notas(cfg, i, m) if eh_zettel(cfg, sg["caminho"]) and sg["caminho"] not in ja_fixou])
    return {
        "trilha": t.get("id"), "materia": {"codigo": m["codigo"], "nome": m["nome"]},
        "item": {"id": i["id"], "titulo": i["titulo"], "feito": i["feito"]},
        "pagina": pagina,
        "pagina_nova": cad,
        "zettel": zettel[:5],
        "pasta_zettel": cfg.get("pasta_zettel", "000 Zettelkasten"),
        "notebook": {"caminho": str(nb), "existe": nb.exists(),
                     "outros": i["prova"]["arquivos"]},
        "fontes": m["fontes_links"],
        "busca_youtube": "https://www.youtube.com/results?search_query=" + urllib.parse.quote(q),
        "prompt_copilot": prompt_aula(cfg, i, m, aula_path(cfg, t, i), None),
        "aula": str(aula_path(cfg, t, i).relative_to(cfg["vault_path"])),
        "abertas": abertas, "nota_aberta_no_obsidian": nota_aberta,
        "workspace_livre": workspace_livre(),
    }


def executar_acao(cfg, data: dict) -> str:
    tipo = data.get("tipo")
    t = pick_trilha(cfg, data.get("trilha")) if data.get("trilha") else None
    if tipo == "url":
        url = str(data.get("url", ""))
        if not re.match(r"^https?://", url):
            return "URL recusada"
        _run_detached(["xdg-open", url])
        return "🌐 abri a fonte no navegador"
    if tipo == "copiar":
        txt = str(data.get("texto", ""))[:4000]
        if shutil.which("wl-copy"):
            subprocess.run(["wl-copy"], input=txt, text=True, env=_hypr_env(), timeout=3)
            return "📋 copiado"
        return "wl-copy não encontrado"
    if tipo == "abrir_nota":
        rel = str(data.get("caminho", ""))
        p = (cfg["vault_path"] / rel).resolve()
        if not p.is_relative_to(cfg["vault_path"].resolve()) or not p.exists():
            return "nota não encontrada"
        _run_detached(["xdg-open", obsidian_uri(cfg, "open", rel)])
        return "📝 abri no Obsidian: " + p.stem
    if tipo == "nova_nota":
        _, m, i = achar_item(cfg, t, str(data.get("id")))
        if not i:
            return "item não encontrado"
        rel = caderno_rel(cfg, t, i)
        if (cfg["vault_path"] / rel).exists():
            _run_detached(["xdg-open", obsidian_uri(cfg, "open", rel)])
            return "📝 o caderno já existia — abri"
        criar_caderno(cfg, rel, pagina_nova_conteudo(i, m))
        return "📝 caderno da aula criado no Obsidian (só o esqueleto — o conteúdo é seu)"
    if tipo == "sessao":
        return sessao(cfg, data)
    if tipo == "preparar":
        _, m, i = achar_item(cfg, t, str(data.get("id")))
        if not i:
            return "item não encontrado"
        fonte = (m.get("fontes_links") or [{}])[0].get("url")
        aula = aula_path(cfg, t, i)
        if not aula.exists() or PREP_INI not in aula.read_text(encoding="utf-8"):
            gerar_aula(cfg, t, m, i, None, fonte)
        return preparar_aula(cfg, t, m, i, aula)
    if tipo == "notebook":
        _, m, i = achar_item(cfg, t, str(data.get("id")))
        if not i:
            return "item não encontrado"
        nb = notebook_path(cfg, t, m, i)
        criado = not nb.exists()
        if criado:
            criar_notebook(nb, t, m, i)
        root = str(Path(cfg["codigo"][0]).expanduser())
        repo = Path(root).name
        ja_aberto = any(j["app"] == "VS Code" and repo in j["titulo"] for j in janelas())
        _run_detached(["code", "-r", str(nb)] if ja_aberto else ["code", root, str(nb)])
        return ("💻 notebook criado e aberto" if criado else "💻 notebook aberto") + (" (na janela do VS Code que já estava aberta)" if ja_aberto else "")
    return "ação desconhecida"


# ---------------------------------------------------------------- servidor
class Handler(http.server.BaseHTTPRequestHandler):
    cfg: dict = {}

    def log_message(self, *a):
        pass

    def _send(self, code, body: bytes, ctype="application/json; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path in ("/", "/index.html"):
            return self._send(200, (HERE / "web" / "index.html").read_bytes(), "text/html; charset=utf-8")
        if path == "/api/state":
            return self._send(200, json.dumps(all_states(self.cfg), ensure_ascii=False).encode())
        if path == "/api/abertas":
            return self._send(200, json.dumps(janelas(), ensure_ascii=False).encode())
        if path == "/api/estudar":
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            t = pick_trilha(self.cfg, (q.get("trilha") or [None])[0])
            return self._send(200, json.dumps(plano_estudo(self.cfg, t, (q.get("id") or [""])[0]), ensure_ascii=False).encode())
        if path == "/api/perfil":
            p = self.cfg["zona_path"] / "Copilot" / "skills" / "sobre-mim" / "SKILL.md"
            return self._send(200, json.dumps({"caminho": str(p.relative_to(self.cfg["vault_path"])) if p.exists() else None,
                                               "vault": self.cfg["vault_nome"]}, ensure_ascii=False).encode())
        if path.startswith("/lousa/"):
            h = lousa.pagina_html(self.cfg, urllib.parse.unquote(path[len("/lousa/"):]))
            if h is None:
                return self._send(404, "<p style='font:18px sans-serif;margin:3em'>Lousa ainda não existe. "
                                       "Rode <code>trilha lousa ID --gerar</code> ou espere o professor terminar de preparar.</p>"
                                  .encode(), "text/html; charset=utf-8")
            return self._send(200, h.encode(), "text/html; charset=utf-8")
        if path == "/api/lousas":
            return self._send(200, json.dumps(lousa.lista(self.cfg), ensure_ascii=False).encode())
        if path.startswith("/static/"):
            base = (HERE / "web").resolve()
            f = (base / urllib.parse.unquote(path[len("/static/"):])).resolve()
            tipos = {".woff2": "font/woff2", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml"}
            if f.is_relative_to(base) and f.is_file() and f.suffix in tipos:
                return self._send(200, f.read_bytes(), tipos[f.suffix])
            return self._send(404, b"")
        if path == "/api/tutor/estado":
            return self._send(200, json.dumps(tutor.estado(self.cfg), ensure_ascii=False).encode())
        self._send(404, b'{"erro":"nao encontrado"}')

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        if path not in ("/api/tick", "/api/acao", "/api/tutor/chat", "/api/tutor/checkin", "/api/tutor/sessao"):
            return self._send(404, b"{}")
        if self.headers.get("Origin") not in (None, f"http://127.0.0.1:{self.cfg['porta']}", f"http://localhost:{self.cfg['porta']}"):
            return self._send(403, b'{"erro":"origem"}')
        n = int(self.headers.get("Content-Length") or 0)
        data = json.loads(self.rfile.read(min(n, 200_000)) or b"{}")
        if path == "/api/tutor/chat":
            t = pick_trilha(self.cfg, data.get("trilha"))
            out = tutor.conversar(self.cfg, t, build_state(self.cfg, t), data.get("mensagens") or [])
            return self._send(200, json.dumps(out, ensure_ascii=False).encode())
        if path == "/api/tutor/checkin":
            return self._send(200, json.dumps(tutor.salvar_checkin(data), ensure_ascii=False).encode())
        if path == "/api/tutor/sessao":
            fim = tutor.encerrar(str(data.get("como") or "terminei"))
            return self._send(200, json.dumps({"ok": bool(fim), "fim": fim}, ensure_ascii=False).encode())
        if path == "/api/acao":
            try:
                msg = executar_acao(self.cfg, data)
            except SystemExit as e:
                msg = str(e)
            return self._send(200, json.dumps({"ok": True, "msg": msg}, ensure_ascii=False).encode())
        t = pick_trilha(self.cfg, data.get("trilha"))
        msg = set_tick(self.cfg, t, str(data.get("id")), bool(data.get("feito")))
        self._send(200, json.dumps({"ok": True, "msg": msg}, ensure_ascii=False).encode())


def porta_aberta(port) -> bool:
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def serve(cfg):
    Handler.cfg = cfg
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", cfg["porta"]), Handler)
    print(f"trilha: http://127.0.0.1:{cfg['porta']}")
    srv.serve_forever()


def abrir(cfg):
    url = f"http://127.0.0.1:{cfg['porta']}"
    if not porta_aberta(cfg["porta"]):
        log = Path("~/.cache/trilha-server.log").expanduser()
        log.parent.mkdir(parents=True, exist_ok=True)
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "serve"], stdout=log.open("a"),
                         stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(50):
            if porta_aberta(cfg["porta"]):
                break
            time.sleep(0.1)
    for cmd in (["omarchy-launch-webapp", url], ["xdg-open", url]):
        if shutil.which(cmd[0]):
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            break
    print(url)


# ---------------------------------------------------------------- CLI
BADGES = [("feito", "✅"), ("nota", "📝"), ("desenho", "✏️"), ("codigo", "💻"), ("cards", "🃏"), ("fixado", "🧠")]


def badge_str(p):
    return "".join(e if p.get(k) else "·" for k, e in BADGES)


def cmd_status(cfg, t, as_json):
    s = build_state(cfg, t)
    if as_json:
        print(json.dumps(s, ensure_ascii=False, indent=1))
        return
    print(f"🎓 {s['nome']}  ·  hoje: {s['hoje']['dia']} ({s['hoje']['peso'] or '—'})")
    for m in s["hoje"]["materias"]:
        p = m["proximo"]
        print(f"  ▶ {m['nome']}: {p['id'] + ' — ' + p['titulo'][:70] if p else 'tudo feito'}")
    print()
    icon = {"concluida": "🏁", "cursando": "🟩", "disponivel": "🟨", "trancada": "🔒"}
    for mod in s["modulos"]:
        print(f"■ {mod['nome']}")
        for m in mod["materias"]:
            pv = f" · prova {m['prova_media']}%" if m["prova_media"] is not None else ""
            print(f"  {icon[m['status']]} {m['emoji']} {m['nome']} ({m['codigo']}) {m['feitos']}/{m['total']}{pv}")
    print("\nLegenda das provas: ✅ feito 📝 nota ✏️ desenho 💻 código 🃏 cards 🧠 fixado/revisando  (use: trilha item ID)")


def cmd_item(cfg, t, iid):
    s = build_state(cfg, t)
    for mod in s["modulos"]:
        for m in mod["materias"]:
            for i in m["itens"]:
                if i["id"] == iid:
                    p = i["prova"]
                    print(f"{iid} — {i['titulo']}\nmatéria: {m['nome']} ({m['codigo']})\nprova: {p['score']}/100  {badge_str(p)}")
                    for k, e in BADGES:
                        print(f"  {e} {k}: {p[k]}")
                    print(f"  notas: {[n['caminho'] for n in p['notas']] or '—'}")
                    print(f"  código: {p['arquivos'] or '—'}")
                    print(f"  cards sem sincronizar com o Anki: {p['cards_sem_sync']} · lapsos: {p['lapses']} · última revisão: {p['ultima_revisao'] or '—'}")
                    return
    sys.exit(f"Item '{iid}' não encontrado.")


def cmd_validar(cfg):
    ok = True
    ts = find_trilhas(cfg)
    for p in ts:
        t = load_trilha(p)
        codes, seen = set(), {}
        print(f"■ {t.get('id')} ({p.relative_to(cfg['vault_path'])})")
        for mod in t.get("modulos", []):
            for mat in mod.get("materias", []):
                c = mat.get("codigo")
                if c in codes:
                    print(f"  ✗ código repetido: {c}"); ok = False
                codes.add(c)
                if mat.get("nota") and not (t["_dir"] / mat["nota"]).with_suffix(".md").exists():
                    print(f"  ✗ {c}: nota não existe: {mat['nota']}"); ok = False
                its = materia_items(t, mat)
                if mat.get("nota") and not its:
                    print(f"  ⚠ {c}: nenhum item casou com {mat.get('itens')}")
                for i in its:
                    if i["id"] in seen and seen[i["id"]] != c:
                        print(f"  ⚠ item {i['id']} está em {seen[i['id']]} e {c}")
                    seen[i["id"]] = c
        for mod in t.get("modulos", []):
            for mat in mod.get("materias", []):
                for r in mat.get("requer") or []:
                    if r not in codes:
                        print(f"  ✗ {mat['codigo']} requer {r}, que não existe"); ok = False
        for c in t.get("matricula") or []:
            if c not in codes:
                print(f"  ✗ matrícula em {c}, que não existe"); ok = False
        notas = {mat["nota"] for mod in t.get("modulos", []) for mat in mod.get("materias", []) if mat.get("nota")}
        for n in sorted(notas):
            soltos = [i["id"] for i in parse_note_items((t["_dir"] / n).with_suffix(".md")) if i["id"] not in seen]
            if soltos:
                print(f"  ⚠ {n}: itens sem matéria: {', '.join(soltos)}")
        print(f"  {len(codes)} matérias, {len(seen)} itens")
    if not ts:
        print("nenhuma trilha"); ok = False
    print("✅ tudo certo" if ok else "❌ corrija os erros acima")
    return ok


NOVA_YAML = """# Trilha: {nome}
# Formato documentado na skill `aprender` (referencias/criar-trilha.md).
id: {id}
nome: "{nome}"
meta: "o que eu quero conseguir fazer ao final"
matricula: [{c1}]          # até 3 matérias ativas (uma pesada, uma média, uma leve)
rodizio: {{seg: pesada, ter: media, qua: pesada, qui: media, sex: pesada, sab: leve, dom: livre}}
links: {{mapa: "", metodo: "900 IA/Materiais/Trilha IA/01 Método.md"}}
modulos:
  - nome: "Módulo 1 · Fundamentos"
    materias:
      - codigo: {c1}
        nome: "Primeira matéria"
        emoji: "📘"
        peso: pesada
        fonte: "fonte principal"
        nota: "Fases/{c1}"
        itens: ["*"]
        requer: []
"""
NOVA_NOTA = """---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-{id}, fase]
---
# {c1} — Primeira matéria

> [!tip] Por que esta matéria

## 📺 Fontes

## 🧾 O que tem lá

## 🎯 Drops
- [ ] **1.1** 🎬 (ver) → 🛠 (fazer)
- [ ] 🎲 Drop livre
- [ ] 🐉 **Chefão {c1}**: (como provar que aprendeu)
"""


def cmd_nova(cfg, tid, nome):
    pasta = cfg["zona_path"] / "Trilhas" / nome
    if pasta.exists():
        sys.exit(f"Já existe: {pasta}")
    (pasta / "Fases").mkdir(parents=True)
    c1 = re.sub(r"[^A-Z0-9]", "", tid.upper())[:4] + "101"
    (pasta / "trilha.yaml").write_text(NOVA_YAML.format(id=tid, nome=nome, c1=c1), encoding="utf-8")
    (pasta / "Fases" / f"{c1}.md").write_text(NOVA_NOTA.format(id=tid, c1=c1), encoding="utf-8")
    print(f"Criada: {pasta}\nEdite trilha.yaml e as notas em Fases/, depois rode: trilha validar")


def main():
    ap = argparse.ArgumentParser(prog="trilha", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trilha", help="id da trilha (padrão: a primeira)")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("serve"); sub.add_parser("abrir"); sub.add_parser("validar")
    s = sub.add_parser("status"); s.add_argument("--json", action="store_true")
    for name in ("item", "tick", "untick"):
        sub.add_parser(name).add_argument("id")
    n = sub.add_parser("nova"); n.add_argument("id"); n.add_argument("nome")
    sub.add_parser("listar")
    lz = sub.add_parser("lousa"); lz.add_argument("alvo"); lz.add_argument("--gerar", action="store_true")
    a = ap.parse_args()
    cfg = load_config()
    if a.cmd in (None, "abrir"):
        return abrir(cfg)
    if a.cmd == "serve":
        return serve(cfg)
    if a.cmd == "validar":
        sys.exit(0 if cmd_validar(cfg) else 1)
    if a.cmd == "nova":
        return cmd_nova(cfg, a.id, a.nome)
    if a.cmd == "listar":
        for p in find_trilhas(cfg):
            t = load_trilha(p)
            print(f"{t.get('id')}\t{t.get('nome')}\t{p.relative_to(cfg['vault_path'])}")
        return
    t = pick_trilha(cfg, a.trilha)
    if a.cmd == "status":
        return cmd_status(cfg, t, a.json)
    if a.cmd == "item":
        return cmd_item(cfg, t, a.id)
    if a.cmd == "lousa":
        return cmd_lousa(cfg, t, a.alvo, a.gerar)
    if a.cmd in ("tick", "untick"):
        print(set_tick(cfg, t, a.id, a.cmd == "tick"))


if __name__ == "__main__":
    main()
