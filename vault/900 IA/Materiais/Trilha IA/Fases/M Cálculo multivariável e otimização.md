---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, fase]
fase: M
---
# MAT201 ✨ Cálculo multivariável e otimização

> [!tip] Por que esta matéria
> Todo treino de modelo é **otimização de uma função de muitas variáveis**. O CS229 (ML301) e o PyTorch (DL301) assumem que você entende gradiente, Jacobiana, Hessiana e convexidade. Sem isso, as derivações do Andrew Ng parecem mágica.

## 📺 Fontes
- **Khan Academy — Multivariable Calculus**, apresentado por Grant Sanderson (o mesmo do 3Blue1Brown): visual, em vídeos curtos. Busque "Khan Academy multivariable calculus".
- **Mathematics for Machine Learning** (Deisenroth, Faisal, Ong) — livro grátis: [mml-book.github.io](https://mml-book.github.io/). Capítulos de cálculo vetorial e otimização contínua.
- **Convex Optimization** (Boyd & Vandenberghe) — livro grátis em [stanford.edu/~boyd/cvxbook](https://web.stanford.edu/~boyd/cvxbook/). Só os capítulos iniciais, como referência.

## 🧾 O que tem lá
- **Derivadas parciais e gradiente:** a direção de maior subida, desenhada como campo de setas.
- **Jacobiana e regra da cadeia em várias variáveis:** é exatamente o que o backprop calcula.
- **Hessiana:** curvatura; por que alguns vales são fáceis de descer e outros não.
- **Convexidade:** quando "descer o morro" garante achar o fundo.
- **Multiplicadores de Lagrange:** otimizar com restrição (aparece na SVM do CS229).

## 🎯 Drops
- [ ] **M.1** 🎬 Khan: derivadas parciais e gradiente → 🛠 plote o campo de gradientes de `f(x,y) = x² + 3y²` com setas
- [ ] **M.2** 🎬 Khan: regra da cadeia multivariável → 🛠 calcule à mão o gradiente de uma rede de 1 neurônio com 2 entradas e confira com PyTorch `autograd`
- [ ] **M.3** 📖 MML: Jacobiana → 🛠 Jacobiana de `softmax` com NumPy, conferida numericamente
- [ ] **M.4** 🎬 Khan: Hessiana e ponto de sela → 🛠 rode GD numa sela e veja onde ele empaca
- [ ] **M.5** 🧠 Convexidade (MML/Boyd) → 🛠 GD numa função convexa vs. não convexa, partindo de 10 pontos aleatórios
- [ ] **M.6** 🎬 Khan: multiplicadores de Lagrange → 🛠 resolva um problema com restrição à mão e com `scipy.optimize`
- [ ] **M.7** 🛠 GD, momentum e Adam implementados do zero, comparados numa mesma função (anime as trajetórias)
- [ ] 🎲 Drop livre
- [ ] 🐉 **Chefão MAT201**: explique com desenho por que o gradiente aponta para a subida mais íngreme; derive o gradiente de uma perda de regressão logística em notação matricial
