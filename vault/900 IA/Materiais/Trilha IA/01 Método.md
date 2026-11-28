---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, metodo]
---
%% Fontes: conhecimento geral da IA + pesquisa na web (lista no fim). Nenhuma nota do usuário foi usada aqui. %%
# 🧪 O Método — "Faz, quebra, desenha"

> [!abstract] Em uma frase
> **Você tenta antes de saber → vê alguém fazendo → copia digitando → hackeia → explica pra IA → escreve sua página (com desenho) + 3 cards.** ~25 minutos. Todo dia. O resto é detalhe.

Mapa: [[00 Mapa]] · Placar: [[02 Painel]] · Modelo de sessão: [[Modelo - Sessão]]

---

## 🔁 O Loop (1 sessão = 1 "drop" ≈ 25 min)

```mermaid
flowchart LR
  P["🔮 Prever<br/>1 min"] --> T["🧗 Tentar sozinho<br/>5 min"]
  T --> V["🎬 Ver<br/>≤10 min"]
  V --> C["⌨️ Copiar digitando<br/>5 min"]
  C --> H["🔧 Hackear<br/>3 min"]
  H --> E["🗣️ Explicar pra IA<br/>2 min"]
  E --> B["🎨 Sua página + 3 cards<br/>3 min"]
  B -.amanhã.-> P
```

| Passo | O que fazer | Por que funciona |
|---|---|---|
| 🔮 **Prever** | Escreva um palpite: "acho que a árvore escolhe o split por…" | Gerar uma resposta antes, mesmo errada, prepara o cérebro para a explicação |
| 🧗 **Tentar** | 5 min no mini-desafio do drop **sem ajuda**. Errar é o objetivo | *Productive failure*: tentar antes da aula melhora o entendimento (Sinha & Kapur 2021, 53 estudos) |
| 🎬 **Ver** | O vídeo/trecho do drop. **No máximo 10–15 min seguidos** | Com a dúvida aberta, a explicação "encaixa" |
| ⌨️ **Copiar** | Digite o código do vídeo **à mão**, sem copiar-colar. (Seu método do CSS!) | Exemplos resolvidos são o melhor para iniciante (*worked examples*); digitar obriga a passar pelo cérebro |
| 🔧 **Hackear** | Mude 1 coisa: outro dataset, outro parâmetro, quebre de propósito | Transforma cópia em construção e prepara a passagem de "copiar" para "criar" |
| 🗣️ **Explicar** | Explique em 3 frases para a IA tutora; ela aponta o que faltou | Explicar e dialogar é o engajamento mais forte (*ICAP*, Chi & Wylie 2014) |
| 🎨 **Caderno → Zettelkasten** | Na aula, **você** anota no caderno (`100 Ensino/Cadernos/`, rascunho). No fim, fixa a ideia permanente em 1 nota do `000 Zettelkasten/` (enriquecendo uma antiga quando houver): 1 desenho (**papel digitalizado** ou Excalidraw — ver [[04 Materiais]]) + 3 linhas suas + 3 cards Anki | Palavra + imagem juntas fixam melhor (*dual coding*); cards = teste espaçado. E pelo contrato do vault: **é escrever que faz aprender** |

> [!tip] Sua regra 90/10
> Bate com a ciência **com um ajuste**: no começo de cada assunto, "prática" = **copiar exemplos digitando** (você é iniciante ali). Conforme o tema fica fácil, os exemplos somem e você cria do zero. Isso é o *expertise reversal effect*: o que ajuda o iniciante atrapalha o avançado — por isso a trilha **acelera quando você vence um chefão**.

> [!example] O seu "book visual"
> O book é a sua pasta `000 Zettelkasten/`: uma página por conceito, cada uma com um desenho e as suas palavras, ligadas entre si com links `[[ ]]`. A visão de grafo do Obsidian vira o mapa do seu cérebro. Use o prefixo de sempre (ex.: `本` para livro, ou crie `学 ` para conceitos da trilha).

---

## 🧠 O que a pesquisa diz (e o que é mito)

> [!success] Comprovado — usamos tudo isso
> - **Testar-se** (*retrieval practice*) e **espaçar no tempo** (*spacing*) foram as duas únicas técnicas avaliadas como de "alta utilidade" na revisão clássica de Dunlosky et al. (2013) → Anki + chefões.
> - **Reler e grifar**: baixa utilidade → proibido "estudar" relendo.
> - **Misturar tipos de problema** (*interleaving*) ensina a escolher a ferramenta certa → revisões misturam fases.
> - **Planos "quando X, então Y"** (*implementation intentions*): efeito médio-grande para cumprir metas (Gollwitzer & Sheeran 2006, d ≈ 0,65) → seu gatilho diário.
> - **Gamificação**: ajuda, mas o efeito é modesto (Sailer & Homner 2020, g ≈ 0,49 no aprendizado) e funciona melhor com **narrativa** e **componente social** → XP + chefões + compartilhar páginas.

> [!warning] Mitos — com carinho, mas honesto
> - **"Sou aprendiz visual"**: a ideia de que ensinar no seu "estilo" melhora o resultado **não tem evidência** (Pashler et al. 2008). Você *prefere* visual — ótimo, preferência importa para **motivação**. Mas o que funciona para todo mundo é **palavra + imagem juntas**. Por isso cada página tem desenho **e** 3 linhas escritas.

---

## 🪝 Gatilhos (o "vício" do bem)

1. **Gatilho fixo (se-então)** — complete e cumpra:
   *"Quando eu ___________ (ex.: terminar o café / voltar do almoço), eu abro o [[02 Painel]] e faço 1 drop."*
2. **O drop vem até você:** o Hermes manda todo dia no Telegram o próximo drop com o mini-desafio. Você não decide o que estudar — só aceita.
3. **Sessão mínima ridícula:** em dia ruim, vale **só Prever + Tentar (6 min)**. Mantém a sequência. Começar é o que importa.
4. **Sequência e XP** no [[02 Painel]]: drop = 10 XP · chefão = 100 XP.
5. **Variedade programada (para quem é explorador):** a cada 5 drops, 1 **🎲 Drop livre**: qualquer coisa *da lista de fontes aprovadas* (um 3Blue1Brown, um puzzle da Jane Street, um projeto maluco).
6. **Chefões 🐉:** no fim de cada bloco, um teste curto com a IA. Passou → **pula** o resto do bloco. Está fácil demais? Peça o chefão antes.
7. **Prova social:** 1 vez por semana, mostre 1 página sua para alguém. Ensinar consolida.

---

## 🚫 Anti tutorial hell — regras de ouro

- **Só fontes da trilha.** Recomendação de rede social vai para o 🅿️ Estacionamento (fim do [[02 Painel]]) e só entra se a IA tutora aprovar.
- **No máximo 3 matérias ativas** (🔴 pesada, 🟡 média, 🟢 leve) e **1 fonte por matéria** — veja a [[03 Grade]]. Alternar entre elas ajuda a fixar; mais do que 3 vira tutorial hell em paralelo.
- **Proporção 1:3** — cada minuto vendo exige 3 fazendo.
- **Toda sessão termina com algo SEU**: código hackeado + página + cards. Sem isso, não marca o drop.
- **Travou 20 min?** Peça dica graduada (dica 1 → dica 2 → solução), nunca a solução direto.

---

## 🤖 Quem faz o quê

| Agente | Papel |
|---|---|
| **Claude (Pro)** | Tutor profundo: você explica de volta, chefões, destravar conceito difícil. Use com moderação (limite de 5 h). |
| **Hermes + DeepSeek** | Entregador: drop diário no Telegram, quizzes extras, crítica das suas páginas (barato). |
| **omp + DeepSeek** | Par de programação no `~/Projects/datasets-lab`: dá **dicas**, não soluções. |
| **Copilot do Obsidian** | Tutor dentro do vault: "me faça 5 perguntas sobre `[[minha nota]]`". |
| **NotebookLM (grátis)** | O conteúdo vem até você: jogue as notas do CS229 ou um paper → **Audio Overview** (podcast) para ouvir andando, mind map, quiz. |
| **Anki** | Repetição espaçada. Os cards nascem das suas notas (`START…END`, plugin já instalado). Use o agendador **FSRS** nas opções do deck. |

> [!question] Preciso assinar algo?
> **Não, por enquanto.** Uma IA (Claude, ChatGPT ou Gemini) + DeepSeek (centavos) + NotebookLM grátis + o resto gratuito cobrem tudo. ChatGPT ou Gemini pagos fariam o mesmo papel do Claude.
> Só pague se **sentir** o limite: **Claude Max** se o Pro travar as sessões de tutor; **Google AI Pro** se quiser mais Audio/Video Overviews por dia no NotebookLM. O livro do Géron é opcional (o código é grátis no GitHub).

---

## 📚 Fontes da pesquisa
- Dunlosky et al. (2013), *Improving Students' Learning With Effective Learning Techniques* — [resumo (AFT)](https://www.aft.org/ae/fall2013/dunlosky)
- Pashler et al. (2008), *Learning Styles: Concepts and Evidence* — [PubMed](https://pubmed.ncbi.nlm.nih.gov/26162104/)
- Sinha & Kapur (2021), *Evidence for Productive Failure* — [resumo](https://phys.org/news/2021-09-productively-wiser.html)
- Sailer & Homner (2020), *The Gamification of Learning: a Meta-analysis* — [Springer](https://link.springer.com/article/10.1007/s10648-019-09498-w)
- Kalyuga (2007), *Expertise Reversal Effect* — [PDF](https://www.uky.edu/~gmswan3/EDC608/Kalyuga2007_Article_ExpertiseReversalEffectAndItsI.pdf)
- Chi & Wylie (2014), *The ICAP Framework* — [PDF](https://csi.asu.edu/wp-content/uploads/2018/01/ChiWylie2014ICAP.pdf)
- Gollwitzer & Sheeran (2006), *Implementation Intentions* — [resumo](https://www.socmot.uni-konstanz.de/publications/implementation-intentions-and-goal-achievement-meta-analysis-effects-and-processes)
- Anki FSRS — [docs](https://docs.ankiweb.net/faqs/what-spaced-repetition-algorithm) · NotebookLM para estudo — [Google](https://blog.google/technology/google-labs/notebooklm-student-features/)
