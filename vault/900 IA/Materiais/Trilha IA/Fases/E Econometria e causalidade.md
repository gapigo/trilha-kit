---
autor: ia
cssclasses: [ia]
fontes: ["https://www.econometrics-with-r.org/", "https://matheusfacure.github.io/python-causality-handbook/landing-page.html", "https://mixtape.scunning.com/", "https://otexts.com/fpp3/regression.html#spurious-regression", "https://api.bcb.gov.br/dados/serie/bcdata.sgs.4390/dados?formato=json"]
tags: [ia, trilha-ia, fase, quant, econometria]
fase: E
---
# ECO501 📊 Econometria e causalidade

> [!tip] Por que esta matéria
> Regressão diz **"andam juntos"**; econometria pergunta **"um causa o outro, ou é ilusão?"**. Em quant, toda estratégia nasce de uma correlação, e a maioria morre porque ela era espúria. A meta é entender 100% este tweet: correlação, R², β, **defasar X**, **controlar por y<sub>t−1</sub>**, **Frisch–Waugh–Lovell**, **erros HAC/Newey–West**, **equação de Fisher**, e por que *"associações não causais"* (tweet do @vrds_rodrigues, Econometria Fácil: Selic real × resultado primário, nov/2026).

## 📺 Fontes (todas grátis)
- **Introduction to Econometrics with R** (Hanck et al.), livro online: [econometrics-with-r.org](https://www.econometrics-with-r.org/). Exemplos em R; refaça em Python com `statsmodels`.
  - [Cap. 4: regressão simples](https://www.econometrics-with-r.org/4.1-simple-linear-regression.html) · [Cap. 5: testes e intervalos de confiança](https://www.econometrics-with-r.org/5-htaciitslrm.html) · [6.1: viés de variável omitida](https://www.econometrics-with-r.org/6.1-omitted-variable-bias.html)
  - [Cap. 14: séries temporais, autorregressão, ADL](https://www.econometrics-with-r.org/14-ittsraf.html) · [15.4: erros-padrão HAC](https://www.econometrics-with-r.org/15.4-hac-standard-errors.html)
- **Causal Inference for the Brave and True** (Matheus Facure, brasileiro, em **Python**): [livro](https://matheusfacure.github.io/python-causality-handbook/landing-page.html)
  - [04: modelos causais em grafo (confundidores)](https://matheusfacure.github.io/python-causality-handbook/04-Graphical-Causal-Models.html) · [05: regressão linear e viés de omissão](https://matheusfacure.github.io/python-causality-handbook/05-The-Unreasonable-Effectiveness-of-Linear-Regression.html) · [22: seção Frisch–Waugh–Lovell](https://matheusfacure.github.io/python-causality-handbook/22-Debiased-Orthogonal-Machine-Learning.html#frisch-waugh-lovell)
- **Causal Inference: The Mixtape** (Scott Cunningham), grátis online: [cap. 4 DAGs](https://mixtape.scunning.com/04-directed_acyclical_graphs) · [cap. 5, seção 5.9 Regressão → FWL](https://mixtape.scunning.com/05-causal_cross_sectional_designs)
- **Forecasting: Principles and Practice**: [regressão espúria](https://otexts.com/fpp3/regression.html#spurious-regression) · [cap. 10 regressão dinâmica](https://otexts.com/fpp3/dynamic-regression.html)
- **statsmodels**: [`cov_type='HAC'` com `maxlags`](https://www.statsmodels.org/stable/generated/statsmodels.regression.linear_model.RegressionResults.get_robustcov_results.html)
- **Dados do Banco Central (SGS)**, API JSON sem cadastro: `https://api.bcb.gov.br/dados/serie/bcdata.sgs.CODIGO/dados?formato=json`. Séries do tweet: **4390** Selic no mês · **5793** resultado primário (% PIB, 12 meses) · **433** IPCA. Confira o nome de cada série no [SGS](https://www3.bcb.gov.br/sgspub/).

## 🧾 O que tem lá
- **r, R², β:** quanto andam juntos, quanto da variação a reta explica, e a inclinação.
- **Controlar uma variável:** o β muda quando você inclui um controle, e o **viés de variável omitida** explica por quê.
- **FWL / regressão parcial:** o β de X numa regressão múltipla é igual ao da regressão "resíduo de y × resíduo de X", e é por isso que os eixos do gráfico da direita são "resíduos".
- **Defasagens:** X em t−18 (o efeito demora) e y<sub>t−1</sub> como controle dinâmico (o juro de hoje depende muito do de ontem).
- **Regressão espúria:** duas séries com tendência "se correlacionam" sem relação nenhuma.
- **HAC/Newey–West:** em série temporal os erros são autocorrelacionados, e o IC comum fica estreito demais.
- **Equação de Fisher:** juro real ≈ juro nominal − inflação.

## 🎯 Drops
- [ ] **E.1** 📖 Hanck cap. 4–5 → 🛠 baixe Selic e primário do SGS e replique o gráfico da **esquerda** (r, R², β, N) com `statsmodels`
- [ ] **E.2** 📖 Equação de Fisher (Selic real) → 🛠 calcule a Selic real em 12 meses com o IPCA e compare com a nominal num gráfico
- [ ] **E.3** 📖 Hanck 6.1 + Facure 05 (viés de omissão) → 🛠 simule um confundidor Z que cria correlação entre X e Y; veja o β sumir ao controlar Z
- [ ] **E.4** 🧠 Facure 04 / Mixtape cap. 4 (DAGs) → ✏️ desenhe o DAG do tweet: primário, Selic de ontem, Selic de hoje, inflação
- [ ] **E.5** 🧠 FWL (Facure 22 ou Mixtape 5.9) → 🛠 prove no código: β da regressão múltipla = β de resíduo × resíduo
- [ ] **E.6** 📖 Hanck cap. 14 (defasagens, AR, ADL) → 🛠 refaça com X em t−18 e controle y<sub>t−1</sub>: replique o gráfico da **direita** e veja o sinal inverter
- [ ] **E.7** 📖 FPP regressão espúria → 🛠 regrida dois passeios aleatórios independentes 1000 vezes e conte quantas vezes "deu significativo"
- [ ] **E.8** 📖 Hanck 15.4 (HAC) → 🛠 compare o IC do β com erro comum e com `cov_type='HAC', cov_kwds={'maxlags': 12}`
- [ ] 🎲 Drop livre
- [ ] 🐉 **Chefão ECO501**: explique o tweet em 5 frases para um amigo: o que cada gráfico mede, por que o sinal inverte, por que nenhum dos dois prova causa, e o que seria preciso para provar
