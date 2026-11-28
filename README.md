# Trilha — faculdade de IA + Quant no Obsidian, com professor de IA

Um sistema de estudo pronto: uma **grade de matérias com pré-requisitos** (estatística, Python, ML, deep learning, LLMs, quant), aulas de ~25 min conduzidas por uma IA, e um app que **mede se você aprendeu de verdade**. O app conta notas escritas por você, desenhos, código e revisões no Anki, não só "marquei como feito".

Tudo começa **zerado**: nenhum drop feito, perfil vazio, sem conversas.

> 📚 **A trilha inteira (grade, matérias e todos os drops): [TRILHA.md](TRILHA.md).** As notas originais ficam em `vault/900 IA/Materiais/Trilha IA/`.

## O que vem aqui

| Pasta | O que é |
|---|---|
| `vault/` | O **vault do Obsidian** (a pasta de notas) já montado: trilha, aulas, comandos, skills da IA, tema, plugins configurados e o contrato humano × IA |
| `app/` | O app **`trilha`**: painel no navegador (`http://127.0.0.1:7531`) com a grade, o botão ▶ Estudar, o 💬 Tutor e o placar de provas |
| `instalar.sh` | Instala tudo (Linux e macOS). No Windows, veja abaixo |
| `AGENTS.md` | Instruções para a **sua IA** (Claude Code, Codex, etc.) instalar e ajustar o kit para você |

## Nunca usou Obsidian nem Anki? Em 1 minuto

- **Obsidian** é um app de notas em Markdown (arquivos `.md` numa pasta, que ele chama de *vault*). As notas se ligam com `[[Nome da nota]]`. Os plugins dão superpoderes: o **Copilot** põe uma IA dentro do Obsidian, e o **Dataview** monta tabelas a partir das notas.
- **Anki** é um app de flashcards com **repetição espaçada**: ele mostra cada card logo antes de você esquecer. O plugin **Obsidian_to_Anki** transforma perguntas das suas notas em cards.
- **Zettelkasten** (`000 Zettelkasten/`) é a sua *wikipédia pessoal*: uma ideia por nota, escrita por você, com links entre as notas. O rascunho da aula vai em outro lugar (`100 Ensino/Cadernos/`).

## O jeito fácil: peça para a sua IA

Abra esta pasta no Claude Code (ou outra IA que roda comandos) e diga:

> Leia o AGENTS.md e instale o kit da trilha para mim.

## Instalar na mão (Linux / macOS)

```bash
git clone <este repositório> ~/trilha-kit && cd ~/trilha-kit
./instalar.sh ~/Obsidian/Trilha
```

O instalador copia o vault, baixa o código dos plugins, cria o comando `trilha`, a config em `~/.config/trilha/` e os links das skills em `~/.claude/skills/`. Ele **nunca sobrescreve** um vault que já existe.

**Windows:** copie a pasta `vault/` para onde quiser, abra no Obsidian e instale os plugins que ele pedir em *Configurações → Plugins da comunidade*. Para o app, instale o [uv](https://docs.astral.sh/uv/) e rode `uv run --script app/trilha.py serve`. Ou peça para a sua IA adaptar o instalador.

## Depois de instalar (o que é só seu)

1. **Obsidian** ([obsidian.md](https://obsidian.md)): *Abrir pasta como vault* → escolha a pasta do vault → **Confiar no autor e ativar plugins**.
2. **Copilot** (barra lateral direita): em *Configurações → Copilot*, escolha a IA e cole a chave. A chave fica no chaveiro do computador e não vai para as notas. Para o modo agente com o Claude, instale o [Claude Code](https://claude.com/claude-code) e aponte o caminho dele no Copilot.
3. **Anki** ([apps.ankiweb.net](https://apps.ankiweb.net)): instale, depois *Ferramentas → Complementos → Obter* e cole o código **2055492159** (AnkiConnect). Deixe o Anki aberto quando for gerar cards. No celular, o AnkiDroid ou o AnkiMobile sincronizam pelo AnkiWeb.
4. **Tutor do app**: crie uma chave em [platform.deepseek.com](https://platform.deepseek.com) (custa centavos) e ponha em `~/.config/trilha/.env` como `DEEPSEEK_API_KEY=...`.
5. **Seu nome**: `aluno:` em `~/.config/trilha/config.yaml`.
6. **Seu perfil**: na primeira conversa, peça à IA "preencha a skill sobre-mim comigo". Ela pergunta e preenche `900 IA/Copilot/skills/sobre-mim/SKILL.md`.

## Como se estuda

1. Rode `trilha`. O painel abre no navegador.
2. Clique numa matéria → **▶ Estudar** no próximo drop. O app abre a aula no Obsidian, cria o **caderno da aula**, abre o notebook e a fonte, e o **professor** (Copilot) já começa a falar. Você só responde.
3. Durante a aula, você anota no caderno (rascunho). No fim, **fixa** a ideia permanente numa nota sua do `000 Zettelkasten/`, com a propriedade `drops: ["ID"]`, e escreve 2–3 cards.
4. Marque o drop no app. O placar de **prova** (0–100) mostra o que falta: nota, desenho, código, cards, revisão.
5. Comece pelo **drop 0.0 (diagnóstico)**: a IA vê o que você já sabe e pula o que não precisa.

Comandos no Copilot (digite `/`): `/Aula`, `/Próximo drop`, `/Me teste`, `/Fechar drop`, `/Chefão`.
O método e a ciência por trás estão em `900 IA/Materiais/Trilha IA/01 Método.md` e `05 Ciência do tutor.md`.

## O contrato humano × IA

A IA só escreve em `900 IA/`. **As suas notas são suas**: ela pergunta, testa e aponta lacunas, mas não escreve por você. Escrever é o que faz aprender. O instalador liga uma trava no Claude Code (`900 IA/_setup/`) para isso valer de verdade. Detalhes: `vault/900 IA/_setup/LEIA-ME.md`.

## Requisitos

Python 3.11+, [uv](https://docs.astral.sh/uv/), Obsidian 1.12+ (para a CLI que deixa o professor começar sozinho: *Configurações → Geral → Avançado → CLI*). Opcional: Node.js (fórmulas na lousa), Anki, Claude Code. O app foi feito no Linux (Hyprland). Em outros sistemas tudo funciona, só sem a arrumação automática das janelas.
