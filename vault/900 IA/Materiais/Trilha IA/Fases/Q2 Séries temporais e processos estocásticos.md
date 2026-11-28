---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, fase, quant]
fase: Q2
---
# QNT501 ✨ Séries temporais e processos estocásticos

> [!tip] Por que esta matéria
> Preços, volumes e sinais de mercado são **séries temporais**, e o modelo por trás delas são **processos estocásticos**. É a ponte entre a estatística da EST301 e o trabalho de um quant.

## 📺 Fontes
- **Forecasting: Principles and Practice** (Hyndman & Athanasopoulos) — livro grátis online em [otexts.com/fpp3](https://otexts.com/fpp3/). Exemplos em R; refaça em Python com `statsmodels`.
- **Stat 110** (cadeias de Markov) — revisão do que você viu em PRB201.
- **Documentação do `statsmodels`** (séries temporais: ARIMA, decomposição, testes).
- Opcional, avançado: *Stochastic Calculus for Finance* (Steven Shreve), vol. I (tempo discreto).

## 🧾 O que tem lá
- **Componentes de uma série:** tendência, sazonalidade, ruído; autocorrelação (ACF/PACF).
- **Estacionariedade:** por que quase todo modelo exige, e como transformar a série para chegar lá.
- **Modelos clássicos:** médias móveis, suavização exponencial, AR/MA/ARIMA.
- **Validação sem trapaça:** nunca embaralhar o tempo; *walk-forward*.
- **Processos estocásticos:** passeio aleatório, martingais, movimento browniano (intuição), cadeias de Markov.

## 🎯 Drops
- [ ] **Q2.1** 📖 FPP cap. de gráficos e decomposição → 🛠 decomponha uma série real (preço de ação, temperatura, buscas do Google)
- [ ] **Q2.2** 🧠 ACF/PACF e estacionariedade → 🛠 teste de Dickey-Fuller antes/depois de diferenciar
- [ ] **Q2.3** 📖 FPP: suavização exponencial → 🛠 previsão com Holt-Winters
- [ ] **Q2.4** 📖 FPP: ARIMA → 🛠 ARIMA em Python e compare com o baseline "amanhã = hoje"
- [ ] **Q2.5** 🧠 Validação walk-forward → 🛠 refaça a Q2.4 sem vazamento do futuro
- [ ] **Q2.6** 🎲 Passeio aleatório e martingal → 🛠 simule 1000 passeios e mostre que "padrões" aparecem em puro ruído
- [ ] **Q2.7** 🧠 Movimento browniano (intuição) → 🛠 simule
- [ ] 🎲 Drop livre: 1 puzzle da Jane Street
- [ ] 🐉 **Chefão QNT501**: dada uma série nova, decomponha, torne estacionária, ajuste um modelo, valide sem vazamento e diga se ele bate o baseline
