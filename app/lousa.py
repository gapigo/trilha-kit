"""Lousa — a página de "copiar do quadro" de cada aula.

O LLM escreve só um JSON (seções e blocos, cada bloco com um MODO de anotação); este módulo renderiza
um HTML editorial em papel pontilhado, servido pelo app em /lousa/<slug>.

Modos (o que fazer com cada bloco):
  ler       📖 só ler          — não anote, entenda
  caderno   ✍️ caderno          — copie à mão (esquema, desenho, setas)
  obsidian  ⌨️ Obsidian         — digite na sua página (LaTeX, definição, lacunas com suas palavras)
  notebook  💻 notebook         — digite o código (não cole)
  cabeca    🧠 de cabeça        — feche a lousa e responda sem olhar
  respiro   ☕ respiro          — pausa curta, olhos fechados, sem tela
"""
from __future__ import annotations

import html
import json
import re
import subprocess
from pathlib import Path

MODOS = {
    "ler": ("📖", "Só ler", "Leia e entenda. Não precisa anotar."),
    "caderno": ("✍️", "Caderno", "Copie à mão no caderno pontilhado: devagar, com as suas cores."),
    "obsidian": ("⌨️", "Obsidian", "Digite na sua página do Obsidian. LaTeX e definições: digitando, não colando."),
    "notebook": ("💻", "Notebook", "Digite no notebook, linha por linha, e rode. Nada de colar."),
    "cabeca": ("🧠", "De cabeça", "Esconda a lousa e responda sem olhar. Depois confira."),
    "respiro": ("☕", "Respiro", "Pausa sem tela. Deixe a memória assentar."),
}
PADRAO = {"texto": "ler", "ideia": "ler", "formula": "obsidian", "codigo": "notebook", "esquema": "caderno",
          "lacunas": "obsidian", "lembrar": "cabeca", "respiro": "respiro", "passos": "caderno"}


# ---------------------------------------------------------------- caminhos
def pasta(cfg) -> Path:
    return cfg["zona_path"] / "Lousas"


def slug_item(t: dict, item_id: str) -> str:
    return f"{t.get('id', 'trilha')}-{item_id}"


def json_path(cfg, slug: str) -> Path:
    slug = re.sub(r"[^\w.\-]", "-", slug)
    return pasta(cfg) / f"{slug}.json"


def url(cfg, slug: str) -> str:
    return f"http://127.0.0.1:{cfg['porta']}/lousa/{slug}"


def carregar(cfg, slug: str) -> dict | None:
    p = json_path(cfg, slug)
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- texto
def _md(s: str) -> str:
    """Markdown mínimo e seguro: **negrito**, *itálico*, `código`, $latex$, [link](url), quebras."""
    s = html.escape(str(s or ""), quote=False)
    maths: list[str] = []

    def guarda(m):
        maths.append(m.group(1))
        return f"\x00{len(maths) - 1}\x00"

    s = re.sub(r"\$([^$\n]+)\$", guarda, s)
    codes: list[str] = []

    def guarda_c(m):
        codes.append(m.group(1))
        return f"\x01{len(codes) - 1}\x01"

    s = re.sub(r"`([^`\n]+)`", guarda_c, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    s = re.sub(r"\x01(\d+)\x01", lambda m: f"<code>{codes[int(m.group(1))]}</code>", s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: f'<span class="tex" data-tex="{html.escape(html.unescape(maths[int(m.group(1))]))}"></span>', s)
    paras = [p.strip() for p in re.split(r"\n\s*\n", s) if p.strip()]
    return "".join(f"<p>{p.replace(chr(10), '<br>')}</p>" for p in paras)


def _svg_limpo(svg: str) -> str:
    """O SVG vem do LLM: tira script, handlers e links javascript."""
    svg = str(svg or "")
    m = re.search(r"<svg\b.*?</svg>", svg, re.S | re.I)
    if not m:
        return ""
    svg = m.group(0)
    svg = re.sub(r"<(script|foreignObject|iframe|image)\b.*?(</\1>|/>)", "", svg, flags=re.S | re.I)
    svg = re.sub(r"\son\w+\s*=\s*(\"[^\"]*\"|'[^']*')", "", svg, flags=re.I)
    svg = re.sub(r"(href\s*=\s*[\"'])\s*javascript:[^\"']*", r"\1#", svg, flags=re.I)
    return svg


def _codigo(src: str, lang: str) -> str:
    linhas = []
    for ln in str(src or "").rstrip("\n").split("\n"):
        e = html.escape(ln, quote=False)
        k = e.find("#") if lang in ("python", "py", "bash", "sh", "r", "") else -1
        if lang in ("js", "javascript", "ts", "c", "cpp", "java", "rust", "go"):
            k = e.find("//")
        if k >= 0:
            e = e[:k] + f'<span class="cm">{e[k:]}</span>'
        linhas.append(f"<span class=\"ln\">{e or ' '}</span>")
    return "".join(linhas)


# ---------------------------------------------------------------- blocos
def _bloco(b: dict, n: str) -> tuple[str, str]:
    tipo = b.get("tipo", "texto")
    modo = b.get("modo") or PADRAO.get(tipo, "ler")
    if modo not in MODOS:
        modo = "ler"
    em, nome, _ = MODOS[modo]
    leg = f'<figcaption>{_md(b["legenda"])}</figcaption>' if b.get("legenda") else ""
    if tipo == "ideia":
        corpo = f'<div class="ideia">{_md(b.get("md"))}</div>'
    elif tipo == "formula":
        tex = str(b.get("latex", ""))
        expl = f'<div class="expl">{_md(b["explica"])}</div>' if b.get("explica") else ""
        corpo = (f'<figure class="formula"><div class="tex-bloco" data-tex="{html.escape(tex)}"></div>{leg}{expl}'
                 f'<div class="fonte-tex"><span class="rot-tex">digite no Obsidian</span><pre>$$\n{html.escape(tex)}\n$$</pre></div></figure>')
    elif tipo == "codigo":
        lang = str(b.get("lang", "python")).lower()
        corpo = (f'<figure class="codigo"><div class="cab"><span>{html.escape(lang)}</span>'
                 f'<span>digite, não cole</span></div><pre class="nocopy">{_codigo(b.get("codigo", ""), lang)}</pre>{leg}</figure>')
    elif tipo == "esquema":
        passos = b.get("passos") or []
        ol = ("<ol class=\"passos\">" + "".join(f"<li>{_md(p)}</li>" for p in passos) + "</ol>") if passos else ""
        corpo = f'<figure class="esquema">{_svg_limpo(b.get("svg"))}{leg}{ol}</figure>'
    elif tipo == "passos":
        corpo = "<ol class=\"passos\">" + "".join(f"<li>{_md(p)}</li>" for p in b.get("itens", [])) + "</ol>"
    elif tipo == "lacunas":
        itens = []
        for it in b.get("itens", []):
            h = _md(it).replace("___", '<span class="lacuna"></span>')
            itens.append(f"<li>{h[3:-4] if h.startswith('<p>') else h}</li>")
        intro = _md(b.get("md") or "Complete **com as suas palavras** na sua página.")
        corpo = f'<div class="lacunas">{intro}<ol>{"".join(itens)}</ol></div>'
    elif tipo == "lembrar":
        perg = "".join(f"<li>{_md(p)[3:-4]}</li>" for p in b.get("itens", []))
        resp = b.get("respostas") or []
        det = ("<details><summary>conferir</summary><ol>" + "".join(f"<li>{_md(r)[3:-4]}</li>" for r in resp)
               + "</ol></details>") if resp else ""
        corpo = f'<div class="lembrar"><ol>{perg}</ol>{det}</div>'
    elif tipo == "respiro":
        seg = int(b.get("segundos") or 120)
        corpo = (f'<div class="respiro">{_md(b.get("md") or "Feche os olhos. Sem celular. Só deixe assentar.")}'
                 f'<button class="timer" data-s="{seg}">▶ {seg // 60}:{seg % 60:02d}</button></div>')
    else:
        corpo = _md(b.get("md"))
    feito = "" if modo in ("ler", "respiro") else f'<label class="ok"><input type="checkbox" data-k="{n}"> {"completei" if tipo == "lacunas" else "copiei" if modo in ("caderno", "obsidian", "notebook") else "respondi"}</label>'
    return modo, (f'<section class="bloco m-{modo}" id="b{n}"><div class="selo" title="{html.escape(MODOS[modo][2])}">'
                  f'<span>{em}</span><b>{nome}</b></div><div class="conteudo">{corpo}</div>{feito}</section>')


def render(d: dict) -> str:
    contagem: dict[str, int] = {}
    secoes = []
    for si, s in enumerate(d.get("secoes", [])):
        blocos = []
        for bi, b in enumerate(s.get("blocos", [])):
            modo, h = _bloco(b, f"{si}-{bi}")
            contagem[modo] = contagem.get(modo, 0) + 1
            blocos.append(h)
        intro = f'<div class="sec-intro">{_md(s["intro"])}</div>' if s.get("intro") else ""
        secoes.append(f'<section class="secao"><h2><span class="num">{si + 1:02d}</span>{html.escape(s.get("titulo", ""))}</h2>'
                      f'{intro}{"".join(blocos)}</section>')
    plano = "".join(f'<li class="m-{k}"><span>{MODOS[k][0]}</span><b>{contagem[k]}×</b><em>{MODOS[k][1]}</em><small>{MODOS[k][2]}</small></li>'
                    for k in MODOS if k in contagem)
    fonte = d.get("fonte") or {}
    fonte_h = (f'<a href="{html.escape(fonte["url"])}" target="_blank" rel="noopener">{html.escape(fonte.get("titulo") or fonte["url"])}</a>'
               if isinstance(fonte, dict) and str(fonte.get("url", "")).startswith("http") else "")
    meta = " · ".join(x for x in [html.escape(str(d.get("materia", ""))),
                                    f"drop {html.escape(str(d['drop']))}" if d.get("drop") else "",
                                    f"~{int(d['tempo_min'])} min" if d.get("tempo_min") else "", fonte_h] if x)
    pagina = (f'<p class="destino">Sua página: <a href="obsidian://open?vault={html.escape(d.get("_vault", "Obsidian"))}&amp;file='
              f'{html.escape(str(d["pagina"]))}">{html.escape(str(d["pagina"]))}</a></p>') if d.get("pagina") else ""
    chave = html.escape(str(d.get("_slug") or d.get("titulo") or "lousa"))
    return TEMPLATE.format(titulo=html.escape(str(d.get("titulo", "Lousa"))), sub=_md(d.get("subtitulo", "")),
                           meta=meta, plano=plano, pagina=pagina, secoes="".join(secoes), chave=chave)


# ---------------------------------------------------------------- geração (Claude CLI)
ESQUEMA = r"""{
  "titulo": "NumPy: o shape manda",
  "subtitulo": "Uma linha de efeito, sem ponto final no meio de frase longa.",
  "materia": "Python para dados", "drop": "0.1", "tempo_min": 12,
  "fonte": {"titulo": "NumPy — absolute basics", "url": "https://..."},
  "pagina": "000 Zettelkasten/Numpy.md",
  "secoes": [
    {"titulo": "A ideia em 1 minuto", "intro": "opcional, 1 frase",
     "blocos": [
       {"tipo": "texto", "md": "parágrafo curto; aceita **negrito**, *itálico*, `código`, $x^2$ e [link](https://...)"},
       {"tipo": "ideia", "md": "a frase que vale a aula inteira"},
       {"tipo": "esquema", "svg": "<svg viewBox='0 0 640 260' ...>...</svg>", "legenda": "...",
        "passos": ["1º desenhe ...", "2º ..."]},
       {"tipo": "formula", "latex": "\\bar{x} = \\frac{1}{n}\\sum_{i=1}^{n} x_i", "legenda": "média", "explica": "cada símbolo em 1 linha"},
       {"tipo": "codigo", "lang": "python", "codigo": "n.mean(axis=0)  # some o eixo 0", "legenda": "..."},
       {"tipo": "passos", "itens": ["...", "..."]},
       {"tipo": "lacunas", "itens": ["O eixo que eu passo no `axis` é o que ___.", "..."]},
       {"tipo": "respiro", "segundos": 120, "md": "..."},
       {"tipo": "lembrar", "itens": ["pergunta 1", "pergunta 2"], "respostas": ["r1", "r2"]}
     ]}
  ]
}"""

GUIA_SVG = """SVG dos esquemas (é o que ele vai COPIAR no caderno, então simples o bastante para desenhar à mão em 2–4 min):
- `viewBox` com largura 640 e altura entre 160 e 360; sem width/height fixos; sem <script>, <image>, <foreignObject>.
- Use estas classes (o CSS da página dá as cores de caneta): `t` = tinta azul (traço principal), `v` = caneta vermelha
  (destaque, setas importantes), `l` = lápis cinza (guias, tracejado), `f` = marca-texto amarelo (preenchimento),
  `rot` = rótulo de texto (manuscrito), `rot-s` = rótulo pequeno. Ex.: <rect class="t" .../>, <text class="rot" ...>.
- Traços grossos (a classe já define), poucos elementos (≤ 30), texto curto, setas com <marker id="seta"> definido no próprio SVG
  usando <path class="v-fill" .../>. Nada de gradiente nem sombra."""


def prompt_gerar(cfg, t: dict, m: dict, i: dict, aula: Path | None, slug: str, pagina: str | None) -> str:
    zona = cfg["zona_ia"]
    rel = aula.relative_to(cfg["vault_path"]) if aula else None
    return f"""Você monta a LOUSA de uma aula para o aluno{(" " + cfg["aluno"]) if cfg.get("aluno") else ""}: a página que ele lê e COPIA depois de assistir à fonte,
como a lousa de um professor. Não converse: devolva só um objeto JSON válido (sem cercas de código).

Leia antes (ferramentas de leitura):
- `{zona}/Copilot/skills/lousa/SKILL.md` (regras de cada modo e do que copiar) e `{zona}/Copilot/skills/sobre-mim/SKILL.md`.
- {f"O roteiro da aula e o material preparado: `{rel}`." if rel else "(sem roteiro de aula)"}
- A nota da matéria: `{m.get('nota') or '(sem nota)'}` — procure o drop **{i['id']}** e as fontes.
- A página dele deste drop, se existir: `{pagina or '(nova)'}` — não repita o que ele já escreveu; complete.

Drop **{i['id']}** de "{m['nome']}": {i['titulo']}

O que a lousa deve ser: o RESUMO do que ele acabou de ver na fonte, em 3–5 seções curtas, ~10–15 min de cópia no total.
Cada bloco tem um MODO (o campo "modo" é opcional; o padrão vem do tipo): texto/ideia → ler · esquema/passos → caderno ·
formula/lacunas → obsidian · codigo → notebook · lembrar → cabeca · respiro → respiro. Distribua assim:
- 📖 ler: pouco texto, só o que liga as coisas (≤ 3 frases por bloco).
- ✍️ caderno: 1–3 esquemas em SVG para ele desenhar à mão, cada um com "passos" de como desenhar.
- ⌨️ obsidian: as fórmulas em LaTeX (quando houver matemática) e 1 bloco de "lacunas" que ele completa com as palavras dele.
- 💻 notebook: 1–3 trechos de código CURTOS (≤ 12 linhas) que valem ser digitados.
- ☕ 1 respiro de 2 min no meio, se a lousa passar de 10 min.
- 🧠 terminar com "lembrar": 2–3 perguntas de lembrança (com respostas curtas) para fazer sem olhar.

{GUIA_SVG}

Formato (siga as chaves; "slug" e caminhos são estes):
{ESQUEMA}

Use "pagina": {json.dumps(pagina or f"000 Zettelkasten/{i['titulo'].split('→')[0].strip()}.md", ensure_ascii=False)}.
Regras: português do Brasil; LaTeX sem $$ (a página põe); só conteúdo correto — se algo vier do seu conhecimento geral e não da fonte,
diga na legenda "(conhecimento geral)"; as lacunas pedem a ideia, não a frase pronta para colar."""


def extrair_json(out: str) -> dict | None:
    a, b = out.find("{"), out.rfind("}")
    if a < 0 or b <= a:
        return None
    try:
        d = json.loads(out[a:b + 1])
    except json.JSONDecodeError:
        return None
    return d if isinstance(d, dict) and d.get("secoes") else None


def gerar(cfg, claude_bin: str, prompt: str, slug: str, extras: dict, modelo: str = "sonnet") -> Path | None:
    out = subprocess.run([claude_bin, "-p", prompt, "--model", modelo, "--output-format", "text",
                          "--allowedTools", "Read", "Grep", "Glob"],
                         cwd=cfg["vault_path"], capture_output=True, text=True, timeout=900).stdout
    d = extrair_json(out)
    if not d:
        return None
    d.update(extras)
    p = json_path(cfg, slug)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def pagina_html(cfg, slug: str) -> str | None:
    d = carregar(cfg, slug)
    if d is None:
        return None
    d["_slug"], d["_vault"] = slug, cfg.get("vault_nome", "Obsidian")
    return render(d)


def lista(cfg) -> list[dict]:
    out = []
    for p in sorted(pasta(cfg).glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        out.append({"slug": p.stem, "titulo": d.get("titulo", p.stem), "materia": d.get("materia", ""), "url": url(cfg, p.stem)})
    return out


# ---------------------------------------------------------------- página
TEMPLATE = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo} · lousa</title>
<link rel="stylesheet" href="/static/vendor/katex/katex.min.css">
<style>
@font-face{{font-family:"Newsreader";src:url(/static/fonts/Newsreader-normal-400_700.woff2) format("woff2");font-weight:400 700}}
@font-face{{font-family:"Newsreader";font-style:italic;src:url(/static/fonts/Newsreader-italic-400_600.woff2) format("woff2");font-weight:400 600}}
@font-face{{font-family:"Plex";src:url(/static/fonts/IBMPlexSans.woff2) format("woff2");font-weight:100 700}}
@font-face{{font-family:"PlexMono";src:url(/static/fonts/IBMPlexMono-normal-500.woff2) format("woff2");font-weight:500}}
:root{{--papel:#fbfaf6;--ponto:#d9d5c9;--tinta:#1f3a68;--texto:#22252b;--suave:#6b6f78;--vermelho:#c2412d;--lapis:#8d9199;
--marca:#ffe98a;--linha:#e7e3d8;
--c-ler:#6b6f78;--c-caderno:#c2412d;--c-obsidian:#6d4bc4;--c-notebook:#1f7a5a;--c-cabeca:#b7791f;--c-respiro:#3b82a0}}
*{{box-sizing:border-box}}
html{{background:var(--papel)}}
body{{margin:0;color:var(--texto);font:17px/1.65 "Plex",system-ui,sans-serif;
background-image:radial-gradient(var(--ponto) 1px,transparent 1.2px);background-size:22px 22px;background-attachment:fixed}}
main{{max-width:760px;margin:0 auto;padding:56px 24px 120px}}
.kicker{{font:600 12px/1 "Plex";letter-spacing:.14em;text-transform:uppercase;color:var(--vermelho)}}
h1{{font:600 clamp(34px,5vw,50px)/1.08 "Newsreader",serif;letter-spacing:-.015em;margin:14px 0 10px;color:#14161a}}
.sub p{{font:italic 400 21px/1.45 "Newsreader",serif;color:#3c4048;margin:0}}
.meta{{color:var(--suave);font-size:14px;margin:18px 0 0;padding-bottom:22px;border-bottom:1px solid var(--linha)}}
.meta a,.destino a{{color:var(--tinta)}}
.plano{{background:#fff;border:1px solid var(--linha);border-radius:4px;padding:18px 20px;margin:28px 0 8px;box-shadow:0 1px 0 #efebe0}}
.plano h3{{font:600 13px/1 "Plex";letter-spacing:.12em;text-transform:uppercase;margin:0 0 12px;color:var(--suave)}}
.plano ul{{list-style:none;margin:0;padding:0;display:grid;gap:8px}}
.plano li{{display:grid;grid-template-columns:24px 30px 92px 1fr;gap:8px;align-items:baseline}}
.plano li em{{font-style:normal;font-weight:600;color:var(--cor)}}
.plano li b{{font-weight:600}} .plano small{{color:var(--suave);font-size:13.5px}}
.progresso{{height:4px;background:var(--linha);border-radius:2px;margin-top:14px;overflow:hidden}}
.progresso i{{display:block;height:100%;width:0;background:var(--tinta);transition:width .3s}}
.destino{{font-size:14px;color:var(--suave);margin:10px 0 0}}
.secao{{margin-top:56px}}
h2{{font:600 28px/1.2 "Newsreader",serif;margin:0 0 6px;display:flex;gap:14px;align-items:baseline}}
h2 .num{{font:500 14px "PlexMono",monospace;color:var(--vermelho)}}
.sec-intro p{{color:var(--suave);margin:0 0 8px}}
.bloco{{position:relative;margin:22px 0;padding-left:18px;border-left:3px solid var(--cor,var(--linha))}}
.bloco p{{margin:0 0 10px}}
.selo{{display:inline-flex;gap:6px;align-items:center;font:600 11.5px/1 "Plex";letter-spacing:.08em;text-transform:uppercase;
color:var(--cor);margin-bottom:8px;cursor:help}}
.selo span{{font-size:14px;letter-spacing:0}}
.m-ler{{--cor:var(--c-ler)}}.m-caderno{{--cor:var(--c-caderno)}}.m-obsidian{{--cor:var(--c-obsidian)}}
.m-notebook{{--cor:var(--c-notebook)}}.m-cabeca{{--cor:var(--c-cabeca)}}.m-respiro{{--cor:var(--c-respiro)}}
.bloco.m-ler{{border-left-color:transparent}}
.ideia{{font:500 23px/1.4 "Newsreader",serif;color:var(--tinta);padding:6px 0}}
.ideia p{{margin:0}} .ideia strong{{background:linear-gradient(transparent 58%,var(--marca) 58%)}}
figure{{margin:0}}
figcaption{{font-size:14px;color:var(--suave);margin-top:8px}} figcaption p{{margin:0}}
.esquema svg{{width:100%;height:auto;background:#fff;border:1px solid var(--linha);border-radius:4px;padding:10px}}
.esquema .t{{fill:none;stroke:var(--tinta);stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}}
.esquema .v{{fill:none;stroke:var(--vermelho);stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}}
.esquema .l{{fill:none;stroke:var(--lapis);stroke-width:1.6;stroke-dasharray:5 5}}
.esquema .f{{fill:var(--marca);stroke:none;opacity:.85}}
.esquema .v-fill{{fill:var(--vermelho)}} .esquema .t-fill{{fill:var(--tinta)}}
.esquema .rot{{font:italic 500 19px "Newsreader",serif;fill:var(--tinta)}}
.esquema .rot-s{{font:500 13px "PlexMono",monospace;fill:var(--suave)}}
.esquema .rot.v,.esquema .rot-v{{font:italic 600 19px "Newsreader",serif;fill:var(--vermelho);stroke:none}}
.passos{{margin:12px 0 0;padding-left:22px;font-size:15.5px}} .passos li{{margin:3px 0}}
.formula{{background:#fff;border:1px solid var(--linha);border-radius:4px;padding:20px 20px 14px}}
.tex-bloco{{font-size:1.35em;text-align:center;overflow-x:auto;padding:6px 0 4px}}
.expl{{font-size:15px;color:#3c4048;margin-top:6px}} .expl p{{margin:0 0 4px}}
.fonte-tex{{margin-top:12px;border-top:1px dashed var(--linha);padding-top:10px}}
.rot-tex{{font:600 11px/1 "Plex";letter-spacing:.1em;text-transform:uppercase;color:var(--c-obsidian)}}
.fonte-tex pre{{margin:6px 0 0;font:500 14px/1.5 "PlexMono",monospace;color:#3a2f63;white-space:pre-wrap;user-select:none}}
.codigo{{background:#fff;border:1px solid var(--linha);border-radius:4px;overflow:hidden}}
.codigo .cab{{display:flex;justify-content:space-between;font:600 11px/1 "Plex";letter-spacing:.1em;text-transform:uppercase;
color:var(--c-notebook);padding:10px 14px;border-bottom:1px solid var(--linha);background:#f6f8f5}}
.codigo pre{{margin:0;padding:14px 14px 14px 0;font:500 14.5px/1.6 "PlexMono",monospace;overflow-x:auto;counter-reset:l}}
.codigo .ln{{display:block;padding-left:50px;position:relative}}
.codigo .ln::before{{counter-increment:l;content:counter(l);position:absolute;left:0;width:34px;text-align:right;color:#b9bcc2}}
.codigo .cm{{color:#8a8f98;font-style:italic}}
.codigo figcaption{{padding:0 14px 12px}}
.nocopy{{user-select:none;-webkit-user-select:none}}
code{{font:500 .88em "PlexMono",monospace;background:#f1eee6;padding:1px 5px;border-radius:3px}}
.lacunas ol,.lembrar ol{{padding-left:22px;margin:8px 0 0}} .lacunas li,.lembrar li{{margin:8px 0}}
.lacuna{{display:inline-block;min-width:150px;border-bottom:2px solid var(--c-obsidian);height:1.1em;vertical-align:-3px}}
.lembrar details{{margin-top:10px;font-size:15px;color:#3c4048}} .lembrar summary{{cursor:pointer;color:var(--c-cabeca);font-weight:600}}
.respiro{{background:#eef5f8;border-radius:4px;padding:16px 18px;color:#24485a}}
.respiro p{{margin:0 0 10px}}
.timer{{font:600 14px "PlexMono",monospace;border:1px solid #9cc3d3;background:#fff;color:#24485a;border-radius:3px;padding:6px 12px;cursor:pointer}}
.ok{{display:inline-flex;gap:6px;align-items:center;margin-top:10px;font-size:13px;color:var(--suave);cursor:pointer;user-select:none}}
.ok input{{accent-color:var(--cor)}}
.bloco.feito .conteudo{{opacity:.55}}
a{{color:var(--tinta)}}
.fim{{margin-top:64px;padding-top:20px;border-top:1px solid var(--linha);color:var(--suave);font-size:14px}}
@media (min-width:1180px){{
 .bloco{{border-left:none;padding-left:0}}
 .selo{{position:absolute;left:-150px;top:2px;width:128px;justify-content:flex-end;text-align:right}}
 .bloco::before{{content:"";position:absolute;left:-12px;top:0;bottom:0;width:3px;background:var(--cor);opacity:.8}}
 .bloco.m-ler::before{{opacity:0}}
}}
@media print{{body{{background:#fff}} .ok,.timer{{display:none}}}}
</style></head>
<body><main>
<div class="kicker">Lousa · para copiar</div>
<h1>{titulo}</h1>
<div class="sub">{sub}</div>
<div class="meta">{meta}</div>
<div class="plano"><h3>Plano de anotação</h3><ul>{plano}</ul><div class="progresso"><i id="barra"></i></div>{pagina}</div>
{secoes}
<div class="fim">Copiou tudo? Fecha o caderno, fotografa as páginas (OneDrive → Digitalizar) e embute na sua nota. Depois, 3 cards seus.</div>
</main>
<script src="/static/vendor/katex/katex.min.js"></script>
<script>
document.querySelectorAll(".tex,.tex-bloco").forEach(e=>{{try{{katex.render(e.dataset.tex,e,{{displayMode:e.classList.contains("tex-bloco"),throwOnError:false}})}}catch(_){{e.textContent=e.dataset.tex}}}});
const K="lousa:{chave}";const st=JSON.parse(localStorage.getItem(K)||"{{}}");
const boxes=[...document.querySelectorAll(".ok input")];
function barra(){{const n=boxes.filter(b=>b.checked).length;document.getElementById("barra").style.width=(boxes.length?100*n/boxes.length:0)+"%"}}
boxes.forEach(b=>{{b.checked=!!st[b.dataset.k];b.closest(".bloco").classList.toggle("feito",b.checked);
 b.onchange=()=>{{st[b.dataset.k]=b.checked;localStorage.setItem(K,JSON.stringify(st));b.closest(".bloco").classList.toggle("feito",b.checked);barra()}}}});barra();
document.querySelectorAll(".timer").forEach(t=>t.onclick=()=>{{let s=+t.dataset.s;t.disabled=true;const f=()=>{{t.textContent=Math.floor(s/60)+":"+String(s%60).padStart(2,"0");if(s--<=0){{t.textContent="✓ pronto";return}}setTimeout(f,1000)}};f()}});
document.querySelectorAll(".nocopy").forEach(p=>p.addEventListener("copy",e=>e.preventDefault()));
</script></body></html>"""
