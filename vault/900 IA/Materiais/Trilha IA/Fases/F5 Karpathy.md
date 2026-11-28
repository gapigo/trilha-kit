---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, fase]
fase: 5
---
# F5 Neural Networks: Zero to Hero (Andrej Karpathy) — do zero ao GPT

> [!quote] Do carrossel
> *"save this one for when the classic models make sense. karpathy builds neural networks from scratch in code, starting with backpropagation and ending with a small gpt. lecture 1 only assumes basic python and some high school calculus."*

> [!tip] O jeito certo de fazer Karpathy (é o seu "copiar 100 sites de CSS")
> 1. **1ª passada:** assista digitando junto, linha por linha (pause muito).
> 2. **2ª passada, outro dia:** refaça **sem o vídeo**. Travou? Volte só no trecho.
> 3. **Hackeie:** treine em português (Machado de Assis, letras de música, nomes brasileiros).
> Essa fase é o maior salto da trilha. Leva meses, e tudo bem.

## 📺 Fontes
- **Página do curso:** [karpathy.ai/zero-to-hero.html](https://karpathy.ai/zero-to-hero.html)
- **Código das aulas:** [github.com/karpathy/nn-zero-to-hero](https://github.com/karpathy/nn-zero-to-hero) · repositórios `karpathy/micrograd`, `karpathy/makemore`, `karpathy/nanoGPT`, `karpathy/build-nanogpt`
- **Depois do curso:** `karpathy/nanochat` (out/2025) — o pipeline completo de um "ChatGPT" pequeno: tokenizer, pré-treino, fine-tune, avaliação e interface. É o projeto final do curso LLM101n que ele está preparando.

## 🧾 O que tem lá
| Aula | O que você constrói | A grande ideia |
|---|---|---|
| 1 micrograd | um motor de autograd minúsculo | backprop é só a regra da cadeia num grafo |
| 2 makemore 1 | modelo de bigramas de nomes | um modelo de linguagem é uma tabela de probabilidades… depois uma rede |
| 3 makemore 2 | MLP de caracteres | embeddings + camadas escondidas |
| 4 makemore 3 | diagnóstico de ativações e gradientes, BatchNorm | por que redes profundas são difíceis de treinar |
| 5 makemore 4 | backprop **manual** de tudo | virar "backprop ninja": nunca mais tratar autograd como mágica |
| 6 makemore 5 | uma WaveNet | arquiteturas hierárquicas |
| 7 GPT | um transformer do zero (Shakespeare) | self-attention, blocos, residual, LayerNorm |
| 8 Tokenizer | BPE do zero | por que LLMs erram contas e soletração |
| 9 GPT-2 | reproduzir o GPT-2 124M | treino de verdade: eficiência, otimização, avaliação |

## 🎯 Drops
- [ ] **5.1a** ⌨️ micrograd, 1ª metade (digitando junto)
- [ ] **5.1b** ⌨️ micrograd, 2ª metade
- [ ] **5.1c** 🔧 micrograd **de memória** + desenhe o grafo de um neurônio
- [ ] 🐉 **Chefão 5.1**: explique backprop num grafo de 5 nós, no quadro, sem consulta
- [ ] **5.2** ⌨️ makemore 1 (bigramas) → 🛠 treine com nomes brasileiros
- [ ] **5.3** ⌨️ makemore 2 (MLP)
- [ ] **5.4** ⌨️ makemore 3 (ativações, BatchNorm) → 🛠 plote histogramas de ativações de uma rede "doente" e de uma "saudável"
- [ ] **5.5** ⌨️ makemore 4 (backprop ninja) — em 2 a 3 drops
- [ ] **5.6** ⌨️ makemore 5 (WaveNet)
- [ ] 🎲 Drop livre
- [ ] **5.7a** ⌨️ GPT do zero, até a self-attention
- [ ] **5.7b** ⌨️ GPT do zero, blocos completos → 🛠 treine em Machado de Assis no CPU
- [ ] **5.7c** 🔧 GPT de memória (só consulte se travar)
- [ ] **5.8** ⌨️ Tokenizer BPE → 🛠 treine um BPE em texto em português e compare com o do GPT-2
- [ ] **5.9** ⌨️ GPT-2 124M (vários drops; o treino grande vai no Colab/Kaggle ou num GPU alugado)
- [ ] 🐉 **Chefão F5**: implemente self-attention de 1 cabeça do zero em 30 min e explique máscara causal, residual e LayerNorm
- [ ] **5.10** 🏆 Bônus: rode o `nanochat` (versão pequena) e escreva o que cada etapa faz
