---
autor: ia
cssclasses: [ia]
tags: [ia]
---

# Contrato humano × IA

**O vault é seu. A IA é leitora e tutora, não autora.**

## As regras

1. **Tudo fora de `900 IA/` é escrito por você.** Nenhuma IA (Copilot, Claude Code, omp, Hermes) cria ou edita nota fora desta pasta.
2. **A IA pode ler qualquer nota sua** para responder, citar e te questionar.
3. **Tudo que a IA gera fica em `900 IA/`**, com `autor: ia` e `cssclasses: [ia]` no topo. Isso deixa a nota roxa e com o selo 🤖, e o guarda do vault corrige sozinho se faltar.
   - `Conversas/` — chats salvos do Copilot
   - `Materiais/` — resumos, quizzes, roteiros de estudo
   - `Prompts/` — comandos do Copilot
4. **Para virar conhecimento seu, reescreva.** Leu algo útil aqui? Crie uma nota em `000 Zettelkasten/` com as suas palavras. Copiar e colar não vale: é escrever que faz aprender.
5. **Links para cá aparecem tracejados e com 🤖** dentro das suas notas. Assim você sempre sabe quando uma ideia veio da IA.

## Como estudar com a IA (estilo NotebookLM, só que ao contrário)

- **Pergunte sobre suas notas:** abra o Copilot (ícone na barra lateral), use o modo de busca no vault e pergunte. Ele responde citando `[[suas notas]]`.
- **Peça para ser testado, não para receber resumo:** "me faça 5 perguntas sobre [[nota]]", "o que está faltando na minha explicação de X?", "minhas notas sobre A e B se contradizem?".
- **Escreva primeiro, pergunte depois:** escreva sua versão, peça crítica e reescreva você mesmo.

## Onde isso está configurado

Tudo vem do kit em [[900 IA/_setup/LEIA-ME|_setup]], que sincroniza com o vault e roda em Windows, macOS ou Linux sem precisar de IA:

- Regras: `_setup/contrato.json` (fonte única).
- Visual: snippet `contrato-ia.css` (Configurações → Aparência → Snippets CSS).
- IA no Obsidian: plugin Copilot com prompt de sistema de tutor, salvando só em `900 IA/`.
- Agentes de terminal: `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` na raiz do vault, mais a trava no Claude Code.
- Guarda: `_setup/guard.py`, agendado em cada computador.

**Computador novo:** sincronize, feche o Obsidian e rode `setup.cmd` (Windows) ou `sh setup.sh` (macOS/Linux) dentro de `900 IA/_setup/`.
