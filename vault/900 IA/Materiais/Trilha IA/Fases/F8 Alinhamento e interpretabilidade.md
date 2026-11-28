---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, fase]
fase: 8
---
# F8 ✨ Alinhamento, RLHF e interpretabilidade — o núcleo da Anthropic

> [!tip] Por que esta fase
> É o que diferencia a Anthropic: entender **o que acontece dentro** do modelo (interpretabilidade) e **como fazê-lo se comportar bem** (alinhamento). Antes, revise RL na [[F3 CS229]] (bloco 3.7).

## 📺 Fontes
**Alinhamento e RLHF** (busque pelo título)
- *Training language models to follow instructions with human feedback* (InstructGPT, 2022) — o RLHF clássico.
- *Constitutional AI: Harmlessness from AI Feedback* (Anthropic, 2022) — o modelo se critica seguindo princípios escritos.
- *Direct Preference Optimization* (DPO, 2023) — preferências sem um passo de RL separado.

**Interpretabilidade mecanicista** — série *Transformer Circuits*: [transformer-circuits.pub](https://transformer-circuits.pub/)
- *A Mathematical Framework for Transformer Circuits* → *In-context Learning and Induction Heads* → *Toy Models of Superposition* → *Towards Monosemanticity* → *Scaling Monosemanticity*.
- As vagas de interpretabilidade da Anthropic indicam *Zoom In: An Introduction to Circuits* como porta de entrada, e um post do time sobre como se preparar para a área.

**Prática guiada:** **ARENA** (*Alignment Research Engineer Accelerator*) — material aberto com capítulos de transformers e interpretabilidade, RL e evals (usa a biblioteca **TransformerLens** e o **Inspect** do UK AISI). Busque "ARENA alignment research engineer accelerator".

## 🧾 O que tem lá
- **Superposição:** redes guardam mais "conceitos" do que têm neurônios, misturando-os — por isso um neurônio raramente significa uma coisa só.
- **Sparse autoencoders (SAEs):** desmisturam as ativações em "features" interpretáveis (ex.: uma feature para "Golden Gate Bridge").
- **Induction heads:** o circuito que faz o modelo copiar padrões do contexto — a base do *in-context learning*.
- **Constitutional AI:** em vez de só humanos rotulando, o modelo critica e revisa as próprias respostas segundo uma "constituição".

## 🎯 Drops
- [ ] **8.1** 📄 InstructGPT (figuras + método) → 🛠 desenhe o pipeline: pré-treino → SFT → modelo de recompensa → PPO
- [ ] **8.2** 📄 Constitutional AI → 🛠 escreva 5 princípios e faça um LLM se criticar com eles (DeepSeek, barato)
- [ ] **8.3** 📄 DPO → 🛠 explique em 5 linhas a diferença para RLHF
- [ ] **8.4** 📄 *Zoom In* + *A Mathematical Framework* → 🛠 desenhe o "fluxo residual" de um transformer de 1 camada
- [ ] **8.5** ⌨️ ARENA — TransformerLens básico → 🛠 ache uma **induction head** num modelo pequeno
- [ ] **8.6** 📄 *Toy Models of Superposition* → 🛠 reproduza o experimento de brinquedo
- [ ] **8.7** 📄 *Towards / Scaling Monosemanticity* → 🛠 treine um SAE minúsculo nas ativações do seu GPT
- [ ] 🎲 Drop livre
- [ ] 🐉 **Chefão F8**: explique superposição e por que SAEs ajudam; Constitutional AI em 5 linhas; RLHF × DPO
