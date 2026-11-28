---
autor: ia
cssclasses: [ia]
---

# Kit do contrato humano × IA

Leve o contrato para qualquer computador (Windows, macOS, Linux) **sem precisar de IA**. Só é preciso Python 3.8+.

## Em um computador novo

1. **Sincronize a pasta do vault** (OneDrive) e abra-a no Obsidian uma vez.
2. Se o plugin **Copilot** não aparecer, instale-o em *Configurações → Plugins da comunidade → Procurar → "Copilot"*. Normalmente ele já chega pela pasta `.obsidian`.
3. **Feche o Obsidian** e rode o instalador:

| Sistema | Como rodar |
|---|---|
| Windows | duplo clique em `setup.cmd` (ou `py -3 setup.py` no terminal) |
| macOS | no Terminal: `sh "<vault>/900 IA/_setup/setup.command"` |
| Linux | `sh "<vault>/900 IA/_setup/setup.sh"` |

4. Abra o Obsidian e cole a chave do seu LLM em *Configurações → Copilot*. Ela fica no chaveiro do computador e não sincroniza; é o único passo manual por máquina.

Sem Python? Windows: instale em python.org e marque **"Add python.exe to PATH"**. macOS: `xcode-select --install`. Linux: já vem instalado.

## Comandos

```
setup.py              instala ou repara tudo (pode rodar quantas vezes quiser)
setup.py --check      só confere; sai 0 se tudo estiver conforme
setup.py --dry-run    mostra o que faria
setup.py --desinstalar  tira a trava e o agendamento deste computador
setup.py --somente vault,claude,guarda
```

## O que é instalado

| Parte | Onde | O que faz |
|---|---|---|
| **vault** | dentro do vault (sincroniza) | pasta `900 IA/`, `AGENTS.md`/`CLAUDE.md`/`GEMINI.md`, snippet roxo, Copilot só leitura |
| **claude** | `~/.claude/settings.json` deste usuário | trava: o Claude Code não escreve fora de `900 IA/` nem em `_setup/` |
| **guarda** | systemd (Linux), launchd (macOS) ou Agendador de Tarefas (Windows) | carimba arquivos da IA e avisa se surgir IA fora da zona |

## Mudar uma regra

Edite **`contrato.json`** (a fonte única) e rode `setup.py` em cada computador. Para trocar o visual, edite `modelos/contrato-ia.css`; para mudar as instruções dos agentes, edite `modelos/AGENTS.md`. O setup copia os dois para o lugar certo.

## Garantias e limites

- **Forte (técnico):** Copilot sem ferramentas de escrita; Claude Code bloqueado por hook; a guarda nunca altera nada fora de `900 IA/`.
- **Fraco (instrução):** outros agentes (Codex, Gemini, omp, Hermes…) só seguem o `AGENTS.md`. Para eles, o comando `python hook.py --pode "<caminho>"` responde se podem escrever ali.
- A pasta `_setup/` é protegida: só você altera.
