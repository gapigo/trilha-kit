---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, fase]
fase: 1
---
# F1 StatQuest — a intuição de cada algoritmo

> [!quote] Do carrossel
> *"start here. josh starmer takes one algorithm per video and draws it out step by step. once you've seen what an algorithm does, the math has something to stick to."*

> [!tip] Por que esta fase
> É a fase mais **visual** da trilha inteira: cada vídeo é um desenho animado de um algoritmo. Perfeita para você. Mas atenção: StatQuest é **ver**. A regra 1:3 vale — cada vídeo vira código hackeado no `datasets-lab` e uma página sua.

## 📺 Fontes
- **Canal:** [StatQuest with Josh Starmer](https://www.youtube.com/@statquest) (~300 vídeos)
- **Índice de todos os vídeos por tema:** [statquest.org/video-index](https://statquest.org/video-index/)
- **Livros opcionais (pagos):** *The StatQuest Illustrated Guide to Machine Learning* e *…to Neural Networks and AI* — o mesmo conteúdo em quadrinhos.
- Como achar cada drop: busque no YouTube `StatQuest <tema>` (os títulos terminam em "Clearly Explained!!!").

## 🧾 O que tem lá (por bloco)
- **1.1 Estatística:** histogramas, distribuições (normal, etc.), média/variância/desvio, população vs. amostra, p-valores e testes de hipótese, intervalo de confiança, máxima verossimilhança (a ideia de "qual parâmetro torna estes dados mais prováveis").
- **1.2 Regressão:** regressão linear com mínimos quadrados, R², gradiente descendente passo a passo, regressão logística (e como ela é ajustada por verossimilhança, não por mínimos quadrados).
- **1.3 Avaliação:** treino/teste, cross-validation, matriz de confusão, sensibilidade/especificidade, ROC e AUC, bias × variância.
- **1.4 Regularização:** Ridge (encolhe), Lasso (zera), Elastic Net (os dois).
- **1.5 Árvores e ensembles:** árvore de decisão (Gini/impureza), random forest (bagging + aleatoriedade), AdaBoost, Gradient Boost (série de 4), XGBoost (série).
- **1.6 Outros clássicos:** SVM e o *kernel trick*, Naive Bayes, KNN, PCA, t-SNE/UMAP, k-means, clustering hierárquico.
- **1.7 Redes neurais (série):** ideias principais, backpropagation, ReLU, softmax e entropia cruzada, CNN, RNN, LSTM, word embeddings, seq2seq, attention, transformers.

## 🎯 Drops
**1.1 Estatística**
- [ ] **1.1a** 🎬 histogramas + distribuições → 🛠 compare histogramas de 2 colunas de um dataset seu
- [ ] **1.1b** 🎬 média, variância, desvio; população vs. amostra → 🛠 simule 1000 amostras e veja a média das médias
- [ ] **1.1c** 🎬 p-valores + testes de hipótese → 🛠 teste A/B simulado: as duas moedas são iguais?
- [ ] **1.1d** 🎬 máxima verossimilhança → 🛠 ache por força bruta a média que maximiza a verossimilhança de uma normal
- [ ] 🐉 **Chefão 1.1**: explique p-valor sem usar a palavra "probabilidade de a hipótese ser verdadeira"

**1.2 Regressão**
- [ ] **1.2a** 🎬 regressão linear + R² → 🛠 regressão à mão com NumPy, depois com scikit-learn, e compare
- [ ] **1.2b** 🎬 gradiente descendente passo a passo → 🛠 implemente GD para a mesma regressão e anime a reta se ajustando
- [ ] **1.2c** 🎬 regressão logística → 🛠 classifique algo binário do seu interesse e plote a curva S
- [ ] 🐉 **Chefão 1.2**: desenhe como o GD anda na curva de erro e explique por que o passo (learning rate) importa

**1.3 Avaliação**
- [ ] **1.3a** 🎬 treino/teste + cross-validation → 🛠 compare 1 split vs. 5-fold no mesmo modelo
- [ ] **1.3b** 🎬 matriz de confusão + sensibilidade/especificidade → 🛠 monte a matriz do modelo da 1.2c
- [ ] **1.3c** 🎬 ROC e AUC → 🛠 plote a ROC e mude o limiar para ver o efeito
- [ ] **1.3d** 🎬 bias × variância → 🛠 ajuste polinômios de grau 1 a 15 e veja o overfitting acontecer
- [ ] 🐉 **Chefão 1.3**: dado um problema (detectar fraude), escolha e justifique a métrica

**1.4 Regularização**
- [ ] **1.4a** 🎬 Ridge + Lasso + Elastic Net → 🛠 veja os coeficientes encolhendo/zerando conforme o alpha cresce
- [ ] 🐉 **Chefão 1.4**: quando usar Lasso em vez de Ridge?

**1.5 Árvores e ensembles**
- [ ] **1.5a** 🎬 árvore de decisão → 🛠 treine uma árvore e **desenhe-a** (`plot_tree`)
- [ ] **1.5b** 🎬 random forest → 🛠 compare 1 árvore vs. floresta no mesmo dataset
- [ ] **1.5c** 🎬 AdaBoost → 🛠 rode e mude o nº de estimadores
- [ ] **1.5d** 🎬 Gradient Boost (partes 1–4, em 2 drops) → 🛠 implemente um GB de regressão minúsculo à mão
- [ ] **1.5e** 🎬 XGBoost (série) → 🛠 XGBoost num dataset tabular do Kaggle
- [ ] 🎲 Drop livre
- [ ] 🐉 **Chefão 1.5**: por que a floresta reduz variância e o boosting reduz viés?

**1.6 Outros clássicos**
- [ ] **1.6a** 🎬 SVM + kernel trick → 🛠 compare kernel linear vs. RBF num dataset em forma de lua (`make_moons`)
- [ ] **1.6b** 🎬 Naive Bayes + KNN → 🛠 classificador de spam com Naive Bayes
- [ ] **1.6c** 🎬 PCA → 🛠 reduza um dataset para 2D e plote
- [ ] **1.6d** 🎬 t-SNE/UMAP + k-means + hierárquico → 🛠 agrupe algo seu (músicas, jogadores) e nomeie os grupos
- [ ] 🐉 **Chefão 1.6**: explique PCA com um desenho, sem fórmula

**1.7 Redes neurais**
- [ ] **1.7a** 🎬 ideias principais + backpropagation → 🛠 compare com o que você já sabia: o que ficou mais claro?
- [ ] **1.7b** 🎬 ReLU, softmax, entropia cruzada → 🛠 implemente softmax + cross-entropy em NumPy
- [ ] **1.7c** 🎬 CNN → 🛠 aplique um filtro de borda (convolução) numa foto sua
- [ ] **1.7d** 🎬 RNN + LSTM → 🛠 desenhe o fluxo de uma LSTM no Excalidraw
- [ ] **1.7e** 🎬 word embeddings + seq2seq + attention → 🛠 explore embeddings prontos e ache "rei - homem + mulher"
- [ ] **1.7f** 🎬 transformers (e decoder-only) → 🛠 desenhe um transformer de memória e compare com o do vídeo
- [ ] 🎲 Drop livre
- [ ] 🐉 **Chefão F1**: a IA sorteia 5 algoritmos; para cada um, você desenha e explica em 1 min como funciona e quando usar
