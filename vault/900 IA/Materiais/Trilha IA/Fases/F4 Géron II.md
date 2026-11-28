---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, fase]
fase: 4
---
# F4 Géron, Parte II — deep learning com PyTorch

> [!tip] Por que esta fase
> Ponte entre "sei a teoria de redes" (F1, F3) e "construo do zero" (F5). Aqui você aprende a **ferramenta** do mercado: PyTorch.
> Sua máquina não tem GPU dedicada: treine pequeno no notebook e use **Google Colab** ou **Kaggle Notebooks** (GPU grátis) para o que for pesado.

## 📺 Fontes
- Mesmo livro da F2, Parte II · notebooks: [github.com/ageron/handson-mlp](https://github.com/ageron/handson-mlp)
- **3Blue1Brown — série Neural Networks** (capítulos sobre transformers e attention, de 2024): [3blue1brown.com/topics/neural-networks](https://www.3blue1brown.com/topics/neural-networks) — o melhor visual de attention que existe.
- Tutoriais oficiais: [pytorch.org/tutorials](https://pytorch.org/tutorials/)

## 🧾 O que tem lá
Segundo a descrição da O'Reilly, a Parte II cobre: redes neurais e PyTorch, treino de redes profundas (inicialização, normalização, otimizadores, regularização), visão computacional (CNNs), sequências, NLP com attention e **transformers**, modelos pré-treinados incluindo **LLMs**, modelos generativos como **diffusion**, e **aprendizado por reforço**. Confira os capítulos exatos no repositório.

## 🎯 Drops
- [ ] **4.1** ⌨️ Tensores, autograd, loop de treino → 🛠 escreva o loop de treino **de memória** 3 vezes em dias diferentes
- [ ] **4.2** ⌨️ MLP no PyTorch → 🛠 refaça um projeto Atkin tabular com rede neural e compare com o XGBoost
- [ ] **4.3** ⌨️ Treinando redes profundas (BatchNorm, dropout, otimizadores) → 🛠 quebre o treino de propósito (learning rate absurdo, sem normalização) e veja o que acontece
- [ ] **4.4** ⌨️ CNNs → 🛠 classificador de imagens com fotos suas (transfer learning)
- [ ] **4.5** 🎬 3B1B "But what is a GPT?" + "Attention in transformers" → 🛠 desenhe o fluxo de um token
- [ ] **4.6** ⌨️ Sequências e NLP com attention/transformers → 🛠 classificador de texto em português
- [ ] **4.7** ⌨️ Modelos pré-treinados e LLMs → 🛠 use um modelo pequeno do Hugging Face e faça fine-tune leve no Colab
- [ ] 🎲 Drop livre
- [ ] **4.8** ⌨️ Generativos/diffusion (passeio) → 🛠 rode um exemplo no Colab e mude 1 coisa
- [ ] 🐉 **Chefão F4**: loop de treino PyTorch sem consulta + explique overfitting e 3 formas de combater + o que BatchNorm faz
