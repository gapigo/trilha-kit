---
autor: ia
cssclasses: [ia]
name: aprender
description: Sistema de aprendizado do usuário — como ENSINAR, MEDIR e TREINAR ele em qualquer assunto, e como CRIAR uma trilha nova a partir de um conteúdo (curso, livro, playlist, paper, ementa). Inclui o comando `trilha` (webapp + CLI que mostra matérias, marca itens e mede provas de aprendizado: notas, desenhos, código e revisões no Anki). Use quando ele quiser aprender algo novo, pedir para montar/ajustar uma trilha, perguntar o que já sabe ou como está indo, ou quando for preciso marcar ou avaliar o que ele estudou.
metadata:
  copilot-enabled-agents: claude
---

# Aprender — como ensinar e medir o aluno

> Fonte única no vault: `900 IA/Copilot/skills/aprender/` (link em `~/.claude/skills/aprender`).
> Leia também a skill **`sobre-mim`** (quem ele é, manias, o que sabe, o que tem). Cada trilha pode ter uma skill própria (ex.: `trilha-ml`).

## Peças do sistema
| Peça | Onde | Para quê |
|---|---|---|
| **Motor `trilha`** | `~/Projects/trilha/trilha.py` (comando `trilha`) | webapp visual + CLI para agentes; lê as trilhas e mede provas |
| **Trilhas** | qualquer `trilha.yaml` dentro de `900 IA/` no vault | estrutura: módulos, matérias, pré-requisitos, matrícula, rodízio |
| **Notas de fase** | `Fases/*.md` ao lado do `trilha.yaml` | o conteúdo: fontes, resumo, itens `- [ ] **ID** ...` e chefões 🐉 |
| **Caderno da aula** | `100 Ensino/Cadernos/<trilha>/` (escrito POR ELE; o app cria só o esqueleto) | rascunho da aula; o professor diz o que vale anotar |
| **Zettelkasten** | `000 Zettelkasten/` (escritas POR ELE) | wikipédia pessoal: só nota permanente, fixada no fim; `drops: ["ID"]`, desenho, cards Anki |
| **Código** | `~/Projects/datasets-lab` (configurável) | provas: arquivo com prefixo do ID (`0.1-numpy.ipynb`) ou `# drop: 0.1` |
| **Anki** | coleção local do Anki desktop | provas: cards ligados à nota pelo `<!--ID: ...-->` do Obsidian_to_Anki |
| **Drop diário** | Hermes cron 9h → Telegram | gatilho diário (skill da trilha) |
| **📜 Lousa** | skill `lousa` + `~/Projects/trilha/lousa.py` | onde anotar cada momento (📖 ler · ✍️ caderno · ⌨️ Obsidian · 💻 notebook · 🧠 de cabeça · ☕ respiro) e a página HTML para copiar depois do vídeo; `trilha lousa ID` |
| **💬 Tutor** | app `trilha` (`~/Projects/trilha/tutor.py`, DeepSeek) | chat que decide o que estudar e testa; usa sinais medidos (aquecimento de 90 s, cronômetro de sessão, acertos e tempo de resposta) em `~/.local/share/trilha/eventos.jsonl`. Ciência: `900 IA/Materiais/Trilha IA/05 Ciência do tutor.md` |

## Comando `trilha` (use isto, não edite à mão)
```bash
trilha                       # abre o app visual (http://127.0.0.1:7531)
trilha listar                # trilhas existentes
trilha status [--trilha ID]  # hoje, próximos itens, progresso e prova por matéria
trilha status --json         # o mesmo, para você ler
trilha item ID               # provas de um item: feito, nota, desenho, código, cards, fixado
trilha tick ID / untick ID   # marca/desmarca o item na nota de fase
trilha validar               # checa estrutura (rode depois de criar/editar trilha)
trilha nova ID "Nome"        # esqueleto de trilha nova em 900 IA/Trilhas/Nome/
```
No app: tela inicial com os projetos (trilhas + "Eu"); em cada item, **▶ Estudar** abre a página dele no Obsidian (ou sugere qual nota antiga enriquecer, ou cria pelo Obsidian só o esqueleto com `drops`), cria/abre o notebook com o prefixo do ID no VS Code (reaproveitando a janela aberta, detectada via `hyprctl`), abre a fonte e copia o prompt para o Copilot. No Obsidian fica só o que é da sessão: as outras abas e janelas pop-out são fechadas, e ficam as barras laterais (Copilot) e as abas fixadas. Para desligar: `foco_obsidian: false` na config.
Config da máquina: `~/.config/trilha/config.yaml` (vault, pastas de código, caminho do Anki, porta).

## Como MEDIR (o placar de prova, 0–100 por item)
| Prova | Peso | Como o motor detecta |
|---|---|---|
| ✅ feito | 20 | item marcado `[x]` |
| 📝 nota | 25 | nota dele com `drops` contendo o ID e ≥ 40 palavras |
| ✏️ desenho | 10 | a nota embute imagem/Excalidraw |
| 💻 código | 20 | arquivo de código com o prefixo do ID |
| 🃏 cards | 10 | cards no Anki saídos dessa nota |
| 🧠 fixado | 15 | card revisado nos últimos 14 dias ou com intervalo ≥ 21 dias |
Pesos ajustáveis por trilha (`prova:` no `trilha.yaml`). **Marcado sem prova = sinal para revisar**, não bronca.
Prova média baixa numa matéria → proponha um drop de consolidação (escrever a página, um card, um mini-código).
Para itens de leitura/teoria, código é opcional — não cobre.

## Como TREINAR (resumo; detalhes em `referencias/metodo.md`)
1. Loop de ~30 min: 🔮 Prever → 🧗 Tentar 5 min sozinho → 🎬 Ver ≤ 15 min (só assistir) → 📜 Lousa: copiar ✍️⌨️💻 → ☕ → 🔧 Hackear → 🗣️ Explicar → 🎨 página + 3 cards.
   Cada etapa diz ONDE anotar (skill `lousa`). Copiar é fixação e pausa ativa; cada cópia termina com algo dele.
2. Dicas graduadas, nunca solução direto. Tom de conversa, 1–2 perguntas por vez.
3. Até 3 matérias ativas (🔴 pesada, 🟡 média, 🟢 leve) em rodízio semanal. Pré-requisito = chefão vencido.
4. "Tá fácil" → chefão do bloco; passou → marque o bloco (`trilha tick`) e avance.
5. Fonte fora da trilha → estacionamento; só entra se servir à matéria atual (anti tutorial hell).
6. Sessão mínima de 6 min em dia ruim. Nada de culpa.

## Como CRIAR uma trilha nova
Siga `referencias/criar-trilha.md` (formato, IDs, exemplo e checklist). Resumo:
1. Pergunte a meta em 1 frase e quanto tempo por dia ele tem. Leia `sobre-mim` (o que ele já sabe pode virar chefão vencido).
2. Quebre o conteúdo em **matérias** (blocos de 2–8 semanas) com pré-requisitos, agrupadas em módulos.
3. Para cada matéria, uma nota em `Fases/` com fontes (links verificados), "o que tem lá" em bullets curtos, e **drops de ~25 min**
   no formato `- [ ] **ID** 🎬 ver X → 🛠 fazer Y`, terminando num `🐉 **Chefão ...**`.
4. `trilha nova` → preencha `trilha.yaml` → `trilha validar` → mostre `trilha` aberto para ele.
5. Se a trilha for longa, crie uma skill própria (como `trilha-ml`) e, se ele quiser, um drop diário no Hermes.

## Regras do vault (contrato humano × IA)
IA só escreve em `900 IA/` com `autor: ia`, `cssclasses: [ia]`, `fontes: [...]`. As páginas de conhecimento são DELE:
pergunte, teste, aponte lacunas e sugira qual nota antiga dele enriquecer — não escreva por ele. Na dúvida:
`python "900 IA/_setup/hook.py" --pode "<caminho>"`.
