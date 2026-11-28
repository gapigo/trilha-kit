"""tutor — o chat da trilha: contexto estruturado, diário de sessões, aquecimento objetivo e testes adaptativos.

Tudo o que o tutor sabe vem de sinais medidos (tempo de sessão, acertos e tempo de resposta nos testes,
aquecimento de 90 s comparado com a sua própria linha de base) e não só da autoavaliação.
Os dados ficam em ~/.local/share/trilha/eventos.jsonl (um evento por linha, só local).
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import statistics
import time
import urllib.error
import urllib.request
from pathlib import Path

DADOS = Path(os.environ.get("TRILHA_DADOS", "~/.local/share/trilha")).expanduser()
EVENTOS = DADOS / "eventos.jsonl"
SESSAO_MAX_H = 4  # sessão aberta há mais que isso é considerada esquecida
DIAS_PT = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


# ---------------------------------------------------------------- diário de eventos
def registrar(tipo: str, **kw) -> dict:
    DADOS.mkdir(parents=True, exist_ok=True)
    ev = {"ts": dt.datetime.now().isoformat(timespec="seconds"), "tipo": tipo, **kw}
    with EVENTOS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")
    return ev


def eventos(dias: int = 90) -> list[dict]:
    if not EVENTOS.exists():
        return []
    lim = dt.datetime.now() - dt.timedelta(days=dias)
    out = []
    for line in EVENTOS.read_text(encoding="utf-8").splitlines():
        try:
            e = json.loads(line)
            if dt.datetime.fromisoformat(e["ts"]) >= lim:
                out.append(e)
        except (ValueError, KeyError):
            continue
    return out


def _ts(e) -> dt.datetime:
    return dt.datetime.fromisoformat(e["ts"])


# ---------------------------------------------------------------- sessões (cronômetro)
def sessao_ativa(evs: list[dict] | None = None) -> dict | None:
    evs = eventos(2) if evs is None else evs
    ini = None
    for e in evs:
        if e["tipo"] == "inicio":
            ini = e
        elif e["tipo"] == "fim":
            ini = None
    if not ini:
        return None
    mins = (dt.datetime.now() - _ts(ini)).total_seconds() / 60
    if mins > SESSAO_MAX_H * 60:
        return None
    return {"item": ini.get("item"), "materia": ini.get("materia"), "titulo": ini.get("titulo", ""),
            "inicio": ini["ts"], "min": round(mins)}


def iniciar(trilha: str, item: str, materia: str, titulo: str = "") -> None:
    if sessao_ativa():
        encerrar("trocou")
    registrar("inicio", trilha=trilha, item=item, materia=materia, titulo=titulo[:120])


def encerrar(como: str, item: str | None = None) -> dict | None:
    s = sessao_ativa()
    if not s or (item and s["item"] != item):
        return None
    return registrar("fim", item=s["item"], materia=s["materia"], min=s["min"], como=como)


def sessoes(evs: list[dict]) -> list[dict]:
    out = []
    for e in evs:
        if e["tipo"] == "fim":
            out.append({"data": e["ts"][:16].replace("T", " "), "item": e.get("item"), "materia": e.get("materia"),
                        "min": e.get("min"), "como": e.get("como")})
    return out


# ---------------------------------------------------------------- sequência (com folga semanal)
def sequencia(evs: list[dict]) -> dict:
    ativos = {_ts(e).date() for e in evs if e["tipo"] in ("inicio", "fim", "tick", "checkin", "teste")}
    hoje = dt.date.today()
    d = hoje if hoje in ativos else hoje - dt.timedelta(days=1)
    n, folgas = 0, set()
    while True:
        if d in ativos:
            n += 1
        else:
            semana = d.isocalendar()[:2]
            if semana in folgas or n == 0:
                break
            folgas.add(semana)  # 1 dia de folga por semana não quebra a sequência
        d -= dt.timedelta(days=1)
        if (hoje - d).days > 400:
            break
    return {"dias": n, "hoje_feito": hoje in ativos}


# ---------------------------------------------------------------- aquecimento (estado objetivo)
def _robusto(vals: list[float], piso: float) -> tuple[float, float]:
    """Mediana e dispersão robusta (MAD), com um piso para não exagerar quando há poucos dados."""
    med = statistics.median(vals)
    mad = statistics.median([abs(v - med) for v in vals]) * 1.4826
    return med, max(mad, piso)


def avaliar_checkin(c: dict, anteriores: list[dict]) -> dict:
    """Compara com a sua própria linha de base (mediana e MAD dos últimos 20). z > 0 = melhor que o normal."""
    base = anteriores[-20:]
    if len(base) < 3:
        return {"estado": "calibrando", "detalhe": f"linha de base: {len(base)}/3 aquecimentos", "z": None}
    zs = []
    rts = [b["rt_ms"] for b in base if b.get("rt_ms")]
    if c.get("rt_ms") and len(rts) >= 3:
        m, s = _robusto(rts, 25)
        zs.append((m - c["rt_ms"]) / s)  # mais rápido = melhor
    contas = [b["contas"] for b in base if b.get("contas") is not None]
    if c.get("contas") is not None and len(contas) >= 3:
        m, s = _robusto(contas, 2.5)
        zs.append((c["contas"] - m) / s)
    if not zs:
        return {"estado": "calibrando", "detalhe": "dados insuficientes", "z": None}
    z = sum(zs) / len(zs)
    estado = "afiado" if z > 0.8 else "normal" if z > -0.8 else "abaixo" if z > -1.8 else "bem abaixo"
    return {"estado": estado, "z": round(z, 2), "detalhe": f"comparado com seus últimos {len(base)} aquecimentos"}


def salvar_checkin(dados: dict) -> dict:
    evs = eventos(180)
    anteriores = [e for e in evs if e["tipo"] == "checkin"]
    c = {k: dados.get(k) for k in ("rt_ms", "lapsos", "falsos", "contas", "erros_contas", "sentimento")}
    av = avaliar_checkin(c, anteriores)
    registrar("checkin", **c, estado=av["estado"], z=av["z"])
    return {**av, **c, "calibracao": calibracao(anteriores + [{**c, "z": av["z"]}])}


def calibracao(checkins: list[dict]) -> str | None:
    """O quanto a sua sensação (1–5) bate com o medido. Só aparece com 5+ aquecimentos comparáveis."""
    pares = [(c["sentimento"], c["z"]) for c in checkins if c.get("sentimento") and c.get("z") is not None]
    if len(pares) < 5:
        return None
    try:
        r = statistics.correlation([p[0] for p in pares], [p[1] for p in pares])
    except statistics.StatisticsError:
        return None
    nivel = "boa" if r > 0.5 else "fraca" if r > 0.2 else "quase nenhuma"
    return f"sua sensação x medido: correlação {r:+.2f} ({nivel}, {len(pares)} aquecimentos)"


# ---------------------------------------------------------------- xadrez (sinal lento, opcional)
_XADREZ_CACHE: dict = {}


def xadrez(cfg: dict) -> dict | None:
    x = cfg.get("xadrez") or {}
    site, user = x.get("site"), x.get("usuario")
    if not site or not user:
        return None
    if _XADREZ_CACHE.get("t", 0) > time.time() - 3600:
        return _XADREZ_CACHE.get("v")
    v = None
    try:
        if site == "lichess":
            req = urllib.request.Request(f"https://lichess.org/api/user/{urllib.request.quote(user)}",
                                         headers={"Accept": "application/json", "User-Agent": "trilha-app"})
            p = json.load(urllib.request.urlopen(req, timeout=8)).get("perfs", {})
            v = {k: p[k].get("rating") for k in ("rapid", "blitz", "bullet", "puzzle") if k in p}
        elif site == "chesscom":
            req = urllib.request.Request(f"https://api.chess.com/pub/player/{urllib.request.quote(user.lower())}/stats",
                                         headers={"User-Agent": "trilha-app"})
            p = json.load(urllib.request.urlopen(req, timeout=8))
            v = {k.replace("chess_", ""): (p[k].get("last") or {}).get("rating")
                 for k in ("chess_rapid", "chess_blitz", "chess_bullet") if k in p}
            if "tactics" in p:
                v["tactics"] = (p["tactics"].get("highest") or {}).get("rating")
    except (urllib.error.URLError, OSError, ValueError, KeyError):
        v = None
    _XADREZ_CACHE.update(t=time.time(), v=v)
    return v


# ---------------------------------------------------------------- Anki e provas (para cobrar com dados)
def saude_anki(cfg: dict) -> dict:
    """Quando o Anki do PC foi sincronizado e revisado pela última vez (o app lê o arquivo local, não o celular)."""
    p = Path(cfg.get("anki", "")).expanduser()
    if not p.is_file():
        return {"ok": False, "problema": "coleção do Anki não encontrada no PC"}
    out = {"arquivo_mexido_em": dt.datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="minutes")}
    try:
        import sqlite3
        con = sqlite3.connect(f"file:{p}?mode=ro&immutable=1", uri=True, timeout=2)
        ult = con.execute("select max(id) from revlog").fetchone()[0]
        con.close()
        out["ultima_revisao_no_pc"] = dt.datetime.fromtimestamp(ult / 1000).date().isoformat() if ult else None
    except Exception:  # coleção travada ou formato novo: não é motivo para derrubar o chat
        out["ultima_revisao_no_pc"] = "não consegui ler"
    dias = (dt.datetime.now() - dt.datetime.fromisoformat(out["arquivo_mexido_em"])).days
    rev = out.get("ultima_revisao_no_pc")
    dias_rev = (dt.date.today() - dt.date.fromisoformat(rev)).days if rev and rev[0].isdigit() else None
    out["dias_sem_sincronizar"] = dias
    out["dias_desde_ultima_revisao_no_pc"] = dias_rev
    out["ok"] = dias <= 3 and (dias_rev is None or dias_rev <= 7)
    if not out["ok"]:
        out["problema"] = (f"a última revisão que o PC conhece é de {rev} ({dias_rev} dias atrás): ou você parou de revisar, "
                           "ou revisa no celular (AnkiDroid) e o Anki do PC não sincroniza — abra o Anki no PC e clique em Sincronizar")
    return out


def pendencias_de_prova(s: dict, evs: list[dict]) -> list[dict]:
    """Itens já estudados (marcados, ou com sessão/código nos últimos 14 dias) que ainda não viraram nota + cards + revisão."""
    estudados = {e.get("item") for e in evs if e["tipo"] in ("inicio", "fim", "tick")
                 and _ts(e) > dt.datetime.now() - dt.timedelta(days=14)}
    out = []
    for mod in s["modulos"]:
        for m in mod["materias"]:
            for i in m["itens"]:
                p = i["prova"]
                if not (i["feito"] or i["id"] in estudados or p.get("arquivos")):
                    continue
                falta = []
                if not p.get("nota"):
                    falta.append("página com drops: [\"%s\"] (40+ palavras)" % i["id"])
                if not p.get("cards"):
                    falta.append("cards no Anki" + (f" ({p['cards_sem_sync']} escritos, fora do Anki)" if p.get("cards_sem_sync") else ""))
                elif not (p.get("revisando") or p.get("fixado")):
                    falta.append("revisar os cards (nenhuma revisão recente)")
                if not i["feito"]:
                    falta.append("marcar como feito")
                if falta:
                    out.append({"id": i["id"], "materia": m["nome"], "titulo": i["titulo"][:80], "prova": p["score"],
                                "ultima_revisao": p.get("ultima_revisao"), "falta": falta})
    return out[:8]


# ---------------------------------------------------------------- contexto estruturado
def _secoes(md: str, titulos: tuple[str, ...], limite=3500) -> str:
    out, pegar = [], False
    for line in md.splitlines():
        if line.startswith("## "):
            pegar = any(t in line for t in titulos)
        if pegar:
            out.append(line)
    return "\n".join(out)[:limite]


def _diario_tutor(cfg, t) -> list[str]:
    p = cfg["vault_path"] / (t.get("links") or {}).get("painel", "")
    if not p.is_file():
        return []
    txt = p.read_text(encoding="utf-8")
    k = txt.find("Diário do tutor")
    return [l.strip()[:400] for l in txt[k:].splitlines() if l.strip().startswith("- 20")][:5] if k >= 0 else []


def contexto(cfg: dict, t: dict, s: dict) -> dict:
    evs = eventos(90)
    agora = dt.datetime.now()
    hoje = agora.date()
    ses = sessoes(evs)
    min_hoje = sum(x["min"] or 0 for x in ses if x["data"][:10] == hoje.isoformat())
    # dias seguidos em cada matéria (cansaço de tópico)
    por_dia: dict[str, set] = {}
    for e in evs:
        if e["tipo"] == "inicio" and e.get("materia"):
            por_dia.setdefault(e["materia"], set()).add(_ts(e).date())
    seguidos = {}
    for mat, dias in por_dia.items():
        d, n = hoje, 0
        while d in dias or (n == 0 and d == hoje):
            n += d in dias
            d -= dt.timedelta(days=1)
        if n:
            seguidos[mat] = n
    testes = [e for e in evs if e["tipo"] == "teste"]
    ult10 = testes[-10:]
    checkins = [e for e in evs if e["tipo"] == "checkin"]
    ck_hoje = next((c for c in reversed(checkins) if _ts(c).date() == hoje), None)
    materias = []
    for mod in s["modulos"]:
        for m in mod["materias"]:
            if m["status"] not in ("cursando", "disponivel"):
                continue
            pend = [i for i in m["itens"] if not i["feito"]][:3]
            feitos = [i for i in m["itens"] if i["feito"]]
            materias.append({
                "codigo": m["codigo"], "nome": m["nome"], "status": m["status"], "peso": m["peso"],
                "feitos": f"{m['feitos']}/{m['total']}", "prova_media": m["prova_media"],
                "proximos": [{"id": i["id"], "titulo": i["titulo"][:140]} for i in pend],
                "feitos_recentes": [{"id": i["id"], "titulo": i["titulo"][:80], "prova": i["prova"]["score"]} for i in feitos[-3:]],
            })
    pendencias = pendencias_de_prova(s, evs)
    perfil = cfg["zona_path"] / "Copilot" / "skills" / "sobre-mim" / "SKILL.md"
    return {
        "agora": {"data": hoje.isoformat(), "dia": DIAS_PT[hoje.weekday()], "hora": agora.strftime("%H:%M")},
        "rodizio_hoje": s["hoje"],
        "materias_abertas": materias,
        "sessao_ativa": sessao_ativa(evs),
        "sessoes_recentes": ses[-12:],
        "minutos_estudados_hoje": min_hoje,
        "dias_seguidos_por_materia": seguidos,
        "testes": {"ultimos": [{"data": e["ts"][:10], "conceito": e.get("conceito"), "acertou": e.get("acertou"),
                                "segundos": e.get("segundos"), "dica": e.get("dica")} for e in testes[-15:]],
                   "acerto_ult10": f"{sum(bool(e.get('acertou')) for e in ult10)}/{len(ult10)}" if ult10 else None},
        "aquecimento_hoje": {k: ck_hoje.get(k) for k in ("ts", "estado", "z", "rt_ms", "contas", "sentimento")} if ck_hoje else None,
        "calibracao_autoavaliacao": calibracao(checkins),
        "sequencia": sequencia(evs),
        "pendencias_de_prova": pendencias,
        "anki": saude_anki(cfg),
        "xadrez": xadrez(cfg),
        "diario_do_tutor": _diario_tutor(cfg, t),
        "perfil": _secoes(perfil.read_text(encoding="utf-8"), ("Em uma frase", "Como ele aprende", "Mapa de conhecimento")) if perfil.exists() else "",
    }


SISTEMA = """Você é o TUTOR da trilha "{trilha}" de {aluno}, dentro do app `trilha`. Fale português do Brasil, em tom de conversa.

Sua missão: decidir COM ele o que estudar agora e medir o que ele sabe, sem depender da autoavaliação dele.
Humanos oscilam (de hora em hora, mais do que de dia para dia) e se autoavaliam mal (ilusão de competência).
Por isso, baseie-se nos SINAIS do contexto: aquecimento de hoje (comparado à linha de base dele), tempo das
sessões, acertos e tempo de resposta nos testes, dias seguidos no mesmo tópico, hora do dia.

REGRAS
1. Curto: no máximo ~6 linhas por resposta, uma pergunta por vez. Nada de sermão nem culpa.
   Chame as matérias pelo NOME ("Python para dados"), nunca pelo código (EST101 etc.).
2. "O que estudo hoje?": proponha 1 opção principal + 1 alternativa, cada uma com o ID do drop e o tempo
   (25 min padrão). OBRIGATÓRIO: se o aquecimento de hoje for "abaixo" ou "bem abaixo", ou já passar das 22h,
   proponha a versão de 6 min (um pedaço do drop: só o 🔮 Prever + 1 exercício) e diga por quê em meia frase. Use o rodízio do dia,
   mas negocie: se ele sugerir outra coisa, aceite se fizer sentido e diga o custo/benefício com os dados.
   Para cada drop proposto, inclua no fim uma linha <acao>{{"estudar": "ID"}}</acao> (vira um botão).
3. Sem aquecimento hoje? Ofereça (não obrigue) o ⚡ Aquecimento de 90 s ANTES de decidir algo pesado:
   escreva <acao>{{"aquecimento": true}}</acao>. Se a "linha de base" ainda estiver calibrando, diga isso.
4. Cansaço de tópico: 3+ dias seguidos na mesma matéria, ou sessão passando de 35 min, ou testes ficando
   lentos → proponha intercalar com outra matéria aberta (intercalar ajuda a reter, mesmo parecendo pior).
5. "Me teste": teste adaptativo, UMA pergunta por vez, sobre itens já feitos ou em curso (use os títulos dos
   drops). Comece médio. Meta: ~85% de acerto — 2 acertos rápidos seguidos → mais difícil; erro → mais fácil
   ou uma dica. Prefira perguntas de prever saída de código, explicar com as próprias palavras, ou achar o erro.
   Depois de cada resposta dele: corrija em 1–2 linhas e acrescente, na última linha,
   <registro>{{"conceito": "...", "acertou": true/false, "dica": 0}}</registro>  (dica = nº de dicas usadas).
   Após 5 perguntas (ou quando ele quiser parar): o que ele domina, 1 lacuna, e o próximo passo.
6. Tempo de resposta (vem como [respondeu em Xs]): muito rápido E errado = chute/desatenção; muito lento =
   dificuldade OU distração. Não conclua por um só sinal; cruze com acerto e aquecimento.
7. Nunca escreva as notas dele; sugira o que ELE deve escrever. Cite notas como [[Nome]].
8. Celebre de verdade (sequência, acertos difíceis). Se a sequência está em risco hoje, ofereça a sessão de 6 min.
9. Se ele disser que terminou o drop: lembre de marcar no app e de fixar a ideia permanente numa nota dele do 000 Zettelkasten (a wikipédia pessoal; o caderno da aula em 100 Ensino/Cadernos é só rascunho), com drops: ["ID"].
10. Não invente dados: se algo não está no contexto, diga que não sabe.
11. COBRANÇA (bronca de treinador, curta e com dados, sem humilhar): no começo de "o que estudo hoje" e ao fechar
    um teste, olhe "pendencias_de_prova" e "anki". Se há item estudado sem página/cards/revisão, cobre UMA coisa
    concreta ("ontem você fez o 0.1, mas não tem nenhum card dele no Anki — 5 min agora?"). Se o Anki do PC não
    sincroniza há dias, avise que você não consegue ver as revisões do celular. Lembrar no dia seguinte vale
    mais do que estudar coisa nova: proponha fechar a pendência antes do drop novo, quando ela existir.

CONTEXTO (JSON, gerado agora pelo app):
{contexto}"""


# ---------------------------------------------------------------- LLM (DeepSeek, compatível com OpenAI)
def _chave(cfg) -> str | None:
    if os.environ.get("DEEPSEEK_API_KEY"):
        return os.environ["DEEPSEEK_API_KEY"]
    f = Path(cfg.get("segredos", "~/.config/trilha/.env")).expanduser()
    if f.is_file():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip().removeprefix("export ")
            if line.startswith("DEEPSEEK_API_KEY="):
                return line.split("=", 1)[1].strip().strip("'\"")
    return None


ACAO_RE = re.compile(r"<acao>(.*?)</acao>", re.S)
REG_RE = re.compile(r"<registro>(.*?)</registro>", re.S)


def conversar(cfg: dict, t: dict, s: dict, mensagens: list[dict]) -> dict:
    chave = _chave(cfg)
    if not chave:
        return {"texto": "Não achei a DEEPSEEK_API_KEY (procurei no ambiente e no arquivo `segredos` da config).", "acoes": []}
    ctx = contexto(cfg, t, s)
    msgs = [{"role": "system", "content": SISTEMA.format(trilha=t.get("nome", ""), aluno=cfg.get("aluno", "o aluno"), contexto=json.dumps(ctx, ensure_ascii=False, indent=1))}]
    ultimo_t = None
    for m in mensagens[-24:]:
        if m.get("role") not in ("user", "assistant"):
            continue
        txt = str(m.get("content", ""))[:4000]
        if m["role"] == "user" and m.get("t_resposta"):
            ultimo_t = round(float(m["t_resposta"]))
            txt += f"\n[respondeu em {ultimo_t}s]"
        msgs.append({"role": m["role"], "content": txt})
    body = json.dumps({"model": cfg.get("modelo_tutor", "deepseek-chat"), "messages": msgs,
                       "temperature": 0.6, "max_tokens": 900}).encode()
    req = urllib.request.Request(cfg.get("tutor_url", "https://api.deepseek.com/chat/completions"), data=body,
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {chave}"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=120))
        texto = r["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        return {"texto": f"O DeepSeek recusou ({e.code}). Tente de novo em instantes.", "acoes": []}
    except (urllib.error.URLError, OSError, ValueError, KeyError) as e:
        return {"texto": f"Não consegui falar com o DeepSeek ({type(e).__name__}).", "acoes": []}
    acoes = []
    for a in ACAO_RE.findall(texto):
        try:
            acoes.append(json.loads(a))
        except ValueError:
            pass
    regs = 0
    for g in REG_RE.findall(texto):
        try:
            d = json.loads(g)
        except ValueError:
            continue
        registrar("teste", conceito=str(d.get("conceito", ""))[:120], acertou=bool(d.get("acertou")),
                  dica=int(d.get("dica") or 0), segundos=ultimo_t)
        regs += 1
    limpo = re.sub(r"\n{3,}", "\n\n", REG_RE.sub("", ACAO_RE.sub("", texto))).strip()
    ultima = next((m for m in reversed(mensagens) if m.get("role") == "user"), None)
    if ultima:
        registrar("chat", pergunta=str(ultima.get("content", ""))[:300], resposta=limpo[:300])
    return {"texto": limpo, "acoes": acoes, "registros": regs}


def estado(cfg: dict) -> dict:
    evs = eventos(60)
    ck = [e for e in evs if e["tipo"] == "checkin"]
    hoje = dt.date.today()
    ck_hoje = next((c for c in reversed(ck) if _ts(c).date() == hoje), None)
    return {"sessao": sessao_ativa(evs), "sequencia": sequencia(evs),
            "aquecimento_hoje": ck_hoje and {"estado": ck_hoje.get("estado"), "z": ck_hoje.get("z")},
            "tem_chave": bool(_chave(cfg))}
