#!/usr/bin/env python3
"""Instalador do contrato humano × IA. Sem LLM, sem dependências: Python 3.8+ puro.

Em qualquer computador (Windows, macOS, Linux), depois que a pasta do vault
sincronizar:

  python  "<vault>/900 IA/_setup/setup.py"            instala ou repara tudo
  python  "<vault>/900 IA/_setup/setup.py" --check    só confere, não muda nada
  python  "<vault>/900 IA/_setup/setup.py" --desinstalar

Ou dê dois cliques em setup.cmd (Windows), setup.command (macOS) ou rode setup.sh (Linux).

Opções:
  --somente vault,claude,guarda   escolhe as etapas (padrão: todas)
  --dry-run                       mostra o que faria, sem alterar nada
  --os windows|darwin|linux       simula outro sistema (com --dry-run, para testes)

Etapas:
  vault   cria a zona da IA, restaura AGENTS.md/CLAUDE.md/GEMINI.md e o snippet CSS,
          liga o snippet e o plugin Copilot e aplica as configurações do contrato.
  claude  instala a trava de escrita (hook) no Claude Code deste usuário.
  guarda  agenda o guard.py (systemd / launchd / Agendador de Tarefas).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.parse
from pathlib import Path

if sys.version_info < (3, 8):
  sys.exit("Precisa de Python 3.8 ou mais novo.")

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from contrato_core import CONTRATO, KIT, VAULT, ZONA  # noqa: E402

TAG = "vault-ia"          # identifica o que este kit instalou
MODELOS = KIT / "modelos"


class Ctx:
  def __init__(self, args):
    self.check = args.check
    self.dry = args.dry_run or args.check
    self.os = args.os or ("windows" if os.name == "nt" else "darwin" if sys.platform == "darwin" else "linux")
    self.problemas = 0

  def ok(self, msg):
    print(f"  ✔ {msg}")

  def faz(self, msg):
    prefixo = "precisa" if self.check else ("faria" if self.dry else "feito")
    print(f"  • [{prefixo}] {msg}")
    if self.check:
      self.problemas += 1
    return not self.dry

  def aviso(self, msg):
    print(f"  ! {msg}")


# ---------------------------------------------------------------- arquivos

def ler_json(p: Path, padrao):
  try:
    return json.loads(p.read_text(encoding="utf-8"))
  except (OSError, ValueError):
    return padrao


def gravar_json(p: Path, dados) -> None:
  p.parent.mkdir(parents=True, exist_ok=True)
  tmp = p.with_name(p.name + ".tmp")
  tmp.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
  os.replace(tmp, p)


def copiar_se_diferente(c: Ctx, origem: Path, destino: Path, nome: str) -> None:
  if destino.exists() and destino.read_bytes() == origem.read_bytes():
    c.ok(f"{nome} em dia")
  elif c.faz(f"{nome} {'atualizado' if destino.exists() else 'criado'}"):
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origem, destino)


# ------------------------------------------------------------------- vault

def etapa_vault(c: Ctx) -> None:
  print(f"\n[vault] {VAULT}")
  for sub in ["", "Conversas", "Materiais", "Prompts/Sistema", "Prompts/Comandos"]:
    d = VAULT / ZONA / sub
    if not d.is_dir() and c.faz(f"pasta {ZONA}/{sub} criada"):
      d.mkdir(parents=True, exist_ok=True)
  for nome in CONTRATO["arquivos_ia_na_raiz"]:
    if (MODELOS / nome).exists():
      copiar_se_diferente(c, MODELOS / nome, VAULT / nome, nome)

  obs = VAULT / ".obsidian"
  if not obs.is_dir():
    c.aviso("pasta .obsidian não encontrada: abra este vault no Obsidian uma vez e rode de novo.")
    return
  snip = CONTRATO["obsidian"]["snippet"]
  copiar_se_diferente(c, MODELOS / f"{snip}.css", obs / "snippets" / f"{snip}.css", f"snippet {snip}.css")

  ap = ler_json(obs / "appearance.json", {})
  if snip in ap.get("enabledCssSnippets", []):
    c.ok(f"snippet {snip} ligado")
  elif c.faz(f"snippet {snip} ligado"):
    ap["enabledCssSnippets"] = sorted(set(ap.get("enabledCssSnippets", [])) | {snip})
    gravar_json(obs / "appearance.json", ap)

  plugins = ler_json(obs / "community-plugins.json", [])
  for pid in CONTRATO["obsidian"]["plugins"]:
    if not (obs / "plugins" / pid / "main.js").exists():
      c.aviso(f"plugin '{pid}' não está instalado neste vault. Instale pelo Obsidian "
              f"(Configurações → Plugins da comunidade → procurar '{pid}') e rode de novo.")
      continue
    if pid in plugins:
      c.ok(f"plugin {pid} ligado")
    elif c.faz(f"plugin {pid} ligado"):
      plugins.append(pid)
      gravar_json(obs / "community-plugins.json", plugins)

  cfg_path = obs / "plugins" / "copilot" / "data.json"
  if (obs / "plugins" / "copilot").is_dir():
    cfg = ler_json(cfg_path, {})
    diferentes = []
    for k, v in CONTRATO["obsidian"]["copilot"].items():
      atual = cfg.get(k)
      if k == "qaExclusions" and isinstance(atual, str):
        atual = ",".join(urllib.parse.unquote(x) for x in atual.split(","))
      if atual != v:
        diferentes.append(k)
    if not diferentes:
      c.ok("Copilot configurado conforme o contrato (só leitura, salva em " + ZONA + "/)")
    elif c.faz("Copilot ajustado: " + ", ".join(diferentes)):
      cfg.update(CONTRATO["obsidian"]["copilot"])
      gravar_json(cfg_path, cfg)
      c.aviso("se o Obsidian estava aberto, feche e rode de novo (ele pode sobrescrever ao fechar).")


# ------------------------------------------------------------- Claude Code

def comando_python(janela: bool = True) -> str:
  exe = Path(sys.executable)
  if os.name == "nt" and not janela:
    w = exe.with_name("pythonw.exe")
    if w.exists():
      exe = w
  return str(exe)


def etapa_claude(c: Ctx, remover: bool = False) -> None:
  settings = Path.home() / ".claude" / "settings.json"
  print(f"\n[claude] {settings}")
  dados = ler_json(settings, {})
  hooks = dados.setdefault("hooks", {}).setdefault("PreToolUse", [])
  nossos = lambda h: any(TAG in x.get("command", "") or "_setup/hook.py" in x.get("command", "").replace("\\", "/")
                         or "vault-ia-hook" in x.get("command", "") for x in h.get("hooks", []))
  outros = [h for h in hooks if not nossos(h)]
  hook_py = (KIT / "hook.py").as_posix()
  py = Path(comando_python()).as_posix()
  desejado = {"matcher": "Edit|Write|MultiEdit|NotebookEdit",
              "hooks": [{"type": "command", "command": f'"{py}" "{hook_py}"', "timeout": 10}]}
  if remover:
    if len(outros) != len(hooks) and c.faz("trava removida do Claude Code"):
      dados["hooks"]["PreToolUse"] = outros
      gravar_json(settings, dados)
    return
  atuais = [h for h in hooks if nossos(h)]
  if atuais == [desejado]:
    c.ok("trava de escrita instalada no Claude Code")
  elif c.faz("trava de escrita " + ("atualizada" if atuais else "instalada") + " no Claude Code"):
    dados["hooks"]["PreToolUse"] = outros + [desejado]
    gravar_json(settings, dados)


# ------------------------------------------------------------------ guarda

def etapa_guarda(c: Ctx, remover: bool = False) -> None:
  print(f"\n[guarda] agendamento no {c.os}")
  {"linux": guarda_linux, "darwin": guarda_mac, "windows": guarda_windows}[c.os](c, remover)


def rodar(c: Ctx, cmd: list[str]) -> None:
  if c.dry:
    print("      $ " + " ".join(cmd))
    return
  r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
  if r.returncode != 0:
    c.aviso(f"comando falhou ({r.returncode}): {' '.join(cmd)}\n      {r.stdout.strip()}")


def guarda_linux(c: Ctx, remover: bool) -> None:
  if not shutil.which("systemctl") and not c.dry:
    c.aviso("sem systemd. Agende no cron: */10 * * * * " + f'"{comando_python()}" "{KIT / "guard.py"}" --quiet')
    return
  d = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "systemd" / "user"
  esc = lambda p: str(p).replace("%", "%%")
  arquivos = {
    f"{TAG}-guard.service": f"""[Unit]
Description=Guarda do contrato humano x IA (vault Obsidian)

[Service]
Type=oneshot
ExecStart="{esc(comando_python())}" "{esc(KIT / 'guard.py')}" --quiet
""",
    f"{TAG}-guard.timer": f"""[Unit]
Description=Guarda do contrato humano x IA, periódico

[Timer]
OnBootSec=3min
OnUnitActiveSec={CONTRATO['guarda']['intervalo_minutos']}min

[Install]
WantedBy=timers.target
""",
    f"{TAG}-guard.path": "[Unit]\nDescription=Guarda do contrato humano x IA, ao surgir arquivo novo\n\n[Path]\n" +
      "".join(f'PathChanged={esc(VAULT / p)}\n' for p in CONTRATO["guarda"]["pastas_vigiadas"]) +
      f"Unit={TAG}-guard.service\n\n[Install]\nWantedBy=default.target\n",
  }
  if remover:
    if any((d / n).exists() for n in arquivos) and c.faz("agendamento systemd removido"):
      rodar(c, ["systemctl", "--user", "disable", "--now", f"{TAG}-guard.timer", f"{TAG}-guard.path"])
      for n in arquivos:
        (d / n).unlink(missing_ok=True)
      rodar(c, ["systemctl", "--user", "daemon-reload"])
    return
  mudou = [n for n, t in arquivos.items() if not (d / n).exists() or (d / n).read_text(encoding="utf-8") != t]
  ativo = c.os == "linux" and bool(shutil.which("systemctl")) and all(
    subprocess.run(["systemctl", "--user", "is-active", "--quiet", u]).returncode == 0
    for u in (f"{TAG}-guard.timer", f"{TAG}-guard.path"))
  if not mudou and ativo:
    c.ok(f"guarda agendada (a cada {CONTRATO['guarda']['intervalo_minutos']} min + ao surgir arquivo)")
    return
  if c.faz("guarda agendada no systemd (timer + path)"):
    d.mkdir(parents=True, exist_ok=True)
    for n, t in arquivos.items():
      (d / n).write_text(t, encoding="utf-8")
  rodar(c, ["systemctl", "--user", "daemon-reload"])
  rodar(c, ["systemctl", "--user", "enable", "--now", f"{TAG}-guard.timer", f"{TAG}-guard.path"])


def guarda_mac(c: Ctx, remover: bool) -> None:
  label = f"com.{TAG}.guard"
  plist = Path.home() / "Library" / "LaunchAgents" / f"{label}.plist"
  uid = str(os.getuid()) if hasattr(os, "getuid") else "501"
  xml = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
  watch = "".join(f"\n    <string>{xml(VAULT / p)}</string>" for p in CONTRATO["guarda"]["pastas_vigiadas"])
  conteudo = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>{label}</string>
  <key>ProgramArguments</key>
  <array>
    <string>{xml(comando_python())}</string>
    <string>{xml(KIT / 'guard.py')}</string>
    <string>--quiet</string>
  </array>
  <key>StartInterval</key><integer>{CONTRATO['guarda']['intervalo_minutos'] * 60}</integer>
  <key>WatchPaths</key>
  <array>{watch}
  </array>
  <key>RunAtLoad</key><true/>
</dict>
</plist>
"""
  if remover:
    if plist.exists() and c.faz("agendamento launchd removido"):
      rodar(c, ["launchctl", "bootout", f"gui/{uid}", str(plist)])
      plist.unlink()
    return
  if plist.exists() and plist.read_text(encoding="utf-8") == conteudo:
    c.ok("guarda agendada no launchd")
    return
  if c.faz("guarda agendada no launchd"):
    plist.parent.mkdir(parents=True, exist_ok=True)
    if plist.exists():
      subprocess.run(["launchctl", "bootout", f"gui/{uid}", str(plist)],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    plist.write_text(conteudo, encoding="utf-8")
  rodar(c, ["launchctl", "bootstrap", f"gui/{uid}", str(plist)])


def guarda_windows(c: Ctx, remover: bool) -> None:
  nome = "VaultIA-Guarda"
  if remover:
    if c.faz("tarefa agendada removida"):
      rodar(c, ["schtasks", "/Delete", "/TN", nome, "/F"])
    return
  existe = os.name == "nt" and subprocess.run(
    ["schtasks", "/Query", "/TN", nome], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
  if c.check and existe:
    c.ok("guarda agendada no Agendador de Tarefas")
    return
  # Fora do --check sempre recria (/F), para pegar caminho novo do Python ou do vault.
  tr = f'"{comando_python(janela=False)}" "{KIT / "guard.py"}" --quiet'
  c.faz(f"guarda agendada no Agendador de Tarefas (a cada {CONTRATO['guarda']['intervalo_minutos']} min)")
  rodar(c, ["schtasks", "/Create", "/F", "/TN", nome, "/SC", "MINUTE",
            "/MO", str(CONTRATO["guarda"]["intervalo_minutos"]), "/TR", tr])


# -------------------------------------------------------------------- main

def main() -> int:
  ap = argparse.ArgumentParser(description="Contrato humano × IA do vault (sem LLM).")
  ap.add_argument("--check", action="store_true", help="só confere, não muda nada")
  ap.add_argument("--dry-run", action="store_true", help="mostra o que faria")
  ap.add_argument("--desinstalar", action="store_true", help="remove trava e agendamento deste computador")
  ap.add_argument("--somente", default="vault,claude,guarda")
  ap.add_argument("--os", choices=["windows", "darwin", "linux"])
  args = ap.parse_args()
  if args.os and not (args.dry_run or args.check):
    ap.error("--os só serve para simular, junto com --dry-run")
  c = Ctx(args)
  etapas = {e.strip() for e in args.somente.split(",")}

  print(f"Contrato humano × IA — vault: {VAULT}\nzona da IA: {ZONA}/  ·  sistema: {c.os}  ·  python: {sys.executable}")
  if args.desinstalar:
    if "claude" in etapas:
      etapa_claude(c, remover=True)
    if "guarda" in etapas:
      etapa_guarda(c, remover=True)
    print("\nPronto. (Arquivos do vault não são apagados: eles sincronizam com os outros computadores.)")
    return 0

  if "vault" in etapas:
    etapa_vault(c)
  if "claude" in etapas:
    etapa_claude(c)
  if "guarda" in etapas:
    etapa_guarda(c)

  if c.check:
    print("\nTudo conforme o contrato." if not c.problemas else
          f"\n{c.problemas} item(ns) fora do contrato. Rode sem --check para corrigir.")
    return 1 if c.problemas else 0
  if not c.dry:
    print("\nPronto. Falta só, se ainda não fez neste computador: colar a chave do seu LLM em "
          "Obsidian → Configurações → Copilot (ela fica no chaveiro local, não sincroniza).")
  return 0


if __name__ == "__main__":
  sys.exit(main())
