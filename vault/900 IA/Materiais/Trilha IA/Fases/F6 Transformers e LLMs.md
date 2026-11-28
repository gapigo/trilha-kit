---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, fase]
fase: 6
---
# F6 ✨ Transformers e LLMs a fundo

> [!tip] Por que esta fase
> O carrossel termina num GPT pequeno. Um engenheiro de LLM precisa saber **por que** cada peça existe e como os modelos de verdade escalam. Aqui você começa a **ler papers**: o método muda para *ler 1 seção → implementar 1 peça*.

> [!info] Como ler paper sem fugir
> Ordem: título → abstract → figuras → conclusão → **só então** o meio. Jogue o PDF no NotebookLM e ouça o Audio Overview antes. Seu entregável é sempre **código**, não resumo.

## 📺 Fontes (papers clássicos — busque pelo título)
- *Attention Is All You Need* (Vaswani et al., 2017) — o transformer original.
- *Language Models are Few-Shot Learners* (GPT-3, 2020) — escala gera habilidades novas.
- *Scaling Laws for Neural Language Models* (Kaplan et al., 2020) — a perda cai de forma previsível com parâmetros, dados e compute.
- *Training Compute-Optimal Large Language Models* ("Chinchilla", 2022) — para um mesmo compute, mais dados e modelo menor.
- Leituras visuais: *The Illustrated Transformer* (Jay Alammar) · *The Annotated Transformer* (Harvard NLP, o paper com código linha a linha).

## 🎯 Drops
- [ ] **6.1** 📄 *Attention Is All You Need* (figuras + seção 3) → 🛠 compare com o seu GPT da [[F5 Karpathy]]: o que é igual e o que mudou
- [ ] **6.2** 📄 *The Annotated Transformer* → 🛠 implemente o encoder-decoder e traduza frases curtas
- [ ] **6.3** 🧠 Posições: sinusoidal vs. RoPE → 🛠 troque a posição do seu GPT por RoPE
- [ ] **6.4** 🧠 KV cache → 🛠 adicione KV cache ao seu GPT e meça o ganho de velocidade
- [ ] **6.5** 📄 Scaling laws + Chinchilla → 🛠 treine 4 GPTs minúsculos de tamanhos diferentes e plote perda × compute
- [ ] **6.6** 🧠 Sampling (temperatura, top-k, top-p) → 🛠 gere texto com cada um e compare
- [ ] **6.7** 🧠 Mixture-of-experts (conceito) → 🛠 desenhe o roteamento
- [ ] **6.8** 🧠 Fine-tuning e LoRA → 🛠 LoRA num modelo pequeno no Colab
- [ ] 🎲 Drop livre
- [ ] 🐉 **Chefão F6**: estime parâmetros e FLOPs de treino de um transformer dado (regra ~6·N·D) e explique o resultado do Chinchilla
