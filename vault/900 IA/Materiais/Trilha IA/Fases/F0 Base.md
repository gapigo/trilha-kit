---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, fase]
fase: 0
---
# F0 ✨ Base — Python, vetores, derivadas, probabilidade

> [!tip] Por que esta fase
> Para não travar nas próximas. **Comece pelo diagnóstico**: é bem provável que você pule metade desta fase.

## 📺 Fontes
- **NumPy — the absolute basics for beginners** (guia oficial; arrays, `shape`, `axis`, broadcasting): [numpy.org/doc/stable/user/absolute_beginners.html](https://numpy.org/doc/stable/user/absolute_beginners.html)
- **pandas — 10 minutes to pandas** (guia oficial; filtrar, `groupby`, juntar): [pandas.pydata.org/docs/user_guide/10min.html](https://pandas.pydata.org/docs/user_guide/10min.html)
- **3Blue1Brown — Essence of Linear Algebra** (vetores e matrizes como movimentos no espaço; o mais visual que existe): [3blue1brown.com/topics/linear-algebra](https://www.3blue1brown.com/topics/linear-algebra)
- **3Blue1Brown — Essence of Calculus** (derivada e regra da cadeia sem decoreba): [3blue1brown.com/topics/calculus](https://www.3blue1brown.com/topics/calculus)
- **StatQuest** — bloco de estatística básica (fica na [[F1 StatQuest]], bloco 1.1).
- **Prática:** `~/Projects/datasets-lab`, pasta `notebooks/fase-0/`.

## 🧾 O que tem lá
- *Linear Algebra* (16 vídeos curtos): vetor, combinação linear, matriz como transformação, multiplicação = compor transformações, determinante = quanto a área estica, inversa, produto escalar, autovetores (as direções que não giram).
- *Calculus* (12 vídeos): derivada como taxa de mudança, regras visuais (produto, cadeia), e por que o gradiente aponta para a subida mais íngreme.

## 🎯 Drops
- [ ] **0.0** 🧭 Diagnóstico com a IA: ela te pergunta sobre as suas notas e o que você já estudou → marca o que você já domina e pula
- [ ] **0.1** ⌨️ NumPy: arrays, `shape`, broadcasting → 🛠 recrie uma planilha de notas da escola como array e calcule médias por linha e coluna sem `for`
- [ ] **0.2** ⌨️ pandas/polars: ler CSV, filtrar, agrupar → 🛠 pegue um CSV do Kaggle que te interesse (futebol? games?) e responda 3 perguntas suas
- [ ] **0.3** ⌨️ matplotlib/seaborn → 🛠 3 gráficos do mesmo dataset; escolha o que melhor conta a história
- [ ] **0.4** 🎬 3B1B Linear Algebra cap. 1–4 → 🛠 implemente rotação de pontos 2D com uma matriz e plote antes/depois
- [ ] **0.5** 🎬 3B1B Linear Algebra cap. 5–9 → 🛠 visualize o determinante como área de um quadrado transformado
- [ ] **0.6** 🎬 3B1B Linear Algebra: produto escalar + autovetores → 🛠 ache os autovetores de uma matriz 2×2 com NumPy e desenhe-os
- [ ] **0.7** 🎬 3B1B Calculus cap. 1–4 → 🛠 derivada numérica `(f(x+h)-f(x))/h` vs. a exata, num gráfico
- [ ] **0.8** 🎬 3B1B Calculus: regra da cadeia → 🛠 derive à mão `sigmoid(w·x+b)` em relação a `w` e confira numericamente
- [ ] **0.9** 🎲 Drop livre (de qualquer fonte aprovada)
- [ ] 🐉 **Chefão F0**: (a) explique a regra da cadeia com um desenho; (b) diga o que `A @ B` exige das dimensões; (c) calcule P(doente | teste positivo) num exemplo de teste médico; (d) em 20 min, carregue um CSV novo e faça 2 gráficos úteis
