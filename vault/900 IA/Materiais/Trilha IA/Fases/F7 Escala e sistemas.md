---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, fase]
fase: 7
---
# F7 ✨ Treino em escala e sistemas

> [!tip] Por que esta fase
> Grande parte do trabalho de engenharia num laboratório de IA é fazer o treino **caber** e **rodar rápido**: memória, banda, paralelismo. Vagas de *research engineer* da Anthropic pedem experiência com otimização de performance e sistemas distribuídos.

## 📺 Fontes
- *How to Scale Your Model* (Google DeepMind) — livro online sobre escalar transformers em TPU/GPU: [jax-ml.github.io/scaling-book](https://jax-ml.github.io/scaling-book/)
- `karpathy/llm.c` — treino de GPT em C/CUDA puro: ver o que o PyTorch esconde.
- Documentação do PyTorch: *mixed precision (AMP)*, *FSDP*, *torch.compile* e o *profiler*.

## 🧾 O que tem lá
- **Como a GPU executa:** compute vs. banda de memória; por que multiplicar matrizes grandes é eficiente e operações pequenas não.
- **Precisão mista** (fp16/bf16) e *gradient checkpointing*: trocar compute por memória.
- **Paralelismo:** de dados, de tensor, de pipeline, e FSDP/ZeRO (dividir pesos, gradientes e estados do otimizador entre GPUs).

## 🎯 Drops
- [ ] **7.1** 📖 Scaling book: compute vs. memória → 🛠 calcule quanto de memória o seu GPT usa por parte (pesos, gradientes, Adam, ativações)
- [ ] **7.2** ⌨️ PyTorch profiler no seu GPT → 🛠 ache o gargalo e explique
- [ ] **7.3** ⌨️ Precisão mista e `torch.compile` (Colab) → 🛠 meça antes/depois
- [ ] **7.4** 📖 Paralelismo de dados, tensor e pipeline → 🛠 desenhe os 3 no Excalidraw
- [ ] **7.5** 📖 FSDP/ZeRO → 🛠 explique o que cada estágio do ZeRO divide
- [ ] **7.6** ⌨️ Passeio pelo `llm.c` → 🛠 ache no código o equivalente de 1 linha do seu GPT
- [ ] 🎲 Drop livre
- [ ] 🐉 **Chefão F7**: calcule a memória para treinar um modelo de N parâmetros com Adam em bf16 e proponha como dividir entre 8 GPUs
