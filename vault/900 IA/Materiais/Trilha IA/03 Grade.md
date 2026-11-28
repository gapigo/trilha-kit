---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, grade]
---
# 🎓 Grade curricular — Engenharia de IA + Quant

> [!tip] 🗺️ Versão visual, com cores e setas: [[Grade visual.canvas|Grade visual]]

> [!abstract] Como funciona
> - **Até 3 matérias ativas** por módulo: 🔴 uma pesada, 🟡 uma média, 🟢 uma leve/divertida.
> - **Pré-requisito = chefão 🐉 vencido.** Só "matricula" numa matéria quando os chefões dos requisitos estiverem marcados.
> - **Rodízio semanal** (alternar fixa mais que fazer uma matéria de cada vez):
>   Seg/Qua/Sex → 🔴 · Ter/Qui → 🟡 · Sáb → 🟢 ou projeto · Dom → descanso ou 🎲 drop livre.
> - Terminou uma matéria antes do módulo acabar? Puxe a próxima cujos requisitos já estejam ok.
> - Os drops de cada matéria estão nas notas de fase (coluna **Drops**). Mapa geral: [[00 Mapa]] · Método: [[01 Método]] · Placar: [[02 Painel]].

## 🕸️ Pré-requisitos

```mermaid
flowchart LR
  subgraph M1["Módulo 1"]
    MAT101["MAT101<br/>Álgebra e Cálculo"]
    COMP101["COMP101<br/>Python p/ dados"]
    EST101["EST101<br/>Intuição de ML"]
    QNT101["QNT101<br/>Probabilidade com puzzles"]
  end
  subgraph M2["Módulo 2"]
    ML201["ML201<br/>ML aplicado"]
    PRB201["PRB201<br/>Probabilidade formal"]
    MAT201["MAT201<br/>Cálculo multivariável<br/>e otimização"]
  end
  subgraph M3["Módulo 3"]
    ML301["ML301<br/>Teoria de ML"]
    DL301["DL301<br/>Deep learning PyTorch"]
    EST301["EST301<br/>Estatística aplicada"]
  end
  subgraph M4["Módulo 4"]
    DL401["DL401<br/>Redes do zero"]
    RL401["RL401<br/>Aprendizado por reforço"]
    QNT401["QNT401<br/>Entrevista quant"]
  end
  subgraph M5["Módulo 5"]
    LLM501["LLM501<br/>Transformers e LLMs"]
    SYS501["SYS501<br/>Escala e sistemas"]
    QNT501["QNT501<br/>Séries temporais e<br/>processos estocásticos"]
    ECO501["ECO501<br/>Econometria e<br/>causalidade"]
  end
  subgraph M6["Módulo 6"]
    ALN601["ALN601<br/>Alinhamento e<br/>interpretabilidade"]
    PES601["PES601<br/>Evals e pesquisa"]
    TCC["TCC<br/>Projeto final"]
  end
  COMP101 --> ML201
  EST101 --> ML201
  MAT101 --> PRB201
  QNT101 --> PRB201
  MAT101 --> MAT201
  ML201 --> ML301
  PRB201 --> ML301
  MAT201 --> ML301
  ML201 --> DL301
  MAT201 --> DL301
  PRB201 --> EST301
  ML201 --> EST301
  DL301 --> DL401
  ML301 --> RL401
  PRB201 --> QNT401
  DL401 --> LLM501
  DL401 --> SYS501
  EST301 --> QNT501
  PRB201 --> QNT501
  EST301 --> ECO501
  PRB201 --> ECO501
  LLM501 --> ALN601
  RL401 --> ALN601
  LLM501 --> PES601
  LLM501 --> TCC
  SYS501 --> TCC
```

## 📅 Grade por módulo (~12 semanas cada)

### Módulo 1 — Fundamentos (sem pré-requisitos)
| Matéria | Peso | Drops | Pré-requisito |
|---|---|---|---|
| **EST101** Intuição de estatística e ML | 🔴 | [[F1 StatQuest]] (blocos 1.1–1.7) | — |
| **MAT101** Álgebra linear e cálculo | 🟡 | [[F0 Base]] (0.4–0.8) | — |
| **COMP101** Python para dados | 🟡 | [[F0 Base]] (0.1–0.3) | — |
| **QNT101** Probabilidade com puzzles | 🟢 | [[Q Trilha Quant]] (Q.1, Q.5 + 🎲 puzzles) | — |

> [!tip] Módulo 1 tem 4 matérias, mas MAT101 + COMP101 são curtas e contam como **uma** 🟡: faça COMP101 primeiro (≈2 semanas) e emende MAT101. Comece com o **drop 0.0 (diagnóstico)**: você deve pular boa parte delas pelo que você já sabe.

### Módulo 2 — Ferramentas
| Matéria | Peso | Drops | Pré-requisito |
|---|---|---|---|
| **ML201** ML aplicado | 🔴 | [[F2 Géron I + Atkin]] | COMP101, EST101 |
| **PRB201** Probabilidade formal | 🟡 | [[Q Trilha Quant]] (Q.2–Q.4, Q.6–Q.7, Stat 110) | MAT101, QNT101 |
| **MAT201** Cálculo multivariável e otimização | 🟢 | [[M Cálculo multivariável e otimização]] | MAT101 |

### Módulo 3 — Teoria e redes
| Matéria | Peso | Drops | Pré-requisito |
|---|---|---|---|
| **ML301** Teoria de ML | 🔴 | [[F3 CS229]] (blocos 3.1–3.6) | ML201, PRB201, MAT201 |
| **DL301** Deep learning com PyTorch | 🟡 | [[F4 Géron II]] | ML201, MAT201 |
| **EST301** Estatística aplicada | 🟢 | [[Q Trilha Quant]] (Q.8, Q.10, ISLP) | PRB201, ML201 |

### Módulo 4 — Construir do zero
| Matéria | Peso | Drops | Pré-requisito |
|---|---|---|---|
| **DL401** Redes do zero (Karpathy) | 🔴 | [[F5 Karpathy]] | DL301 |
| **RL401** Aprendizado por reforço | 🟡 | [[F3 CS229]] (bloco 3.7) + ARENA RL | ML301 |
| **QNT401** Entrevista quant | 🟢 | [[Q Trilha Quant]] (Q.9 + chefão Q) | PRB201 |

### Módulo 5 — LLMs e escala
| Matéria | Peso | Drops | Pré-requisito |
|---|---|---|---|
| **LLM501** Transformers e LLMs | 🔴 | [[F6 Transformers e LLMs]] | DL401 |
| **SYS501** Escala e sistemas | 🟡 | [[F7 Escala e sistemas]] | DL401 (cursar junto com LLM501) |
| **QNT501** Séries temporais e processos estocásticos | 🟢 | [[Q2 Séries temporais e processos estocásticos]] | EST301, PRB201 |
| **ECO501** Econometria e causalidade | 🟢 | [[E Econometria e causalidade]] | EST301, PRB201 (combina com QNT501) |

### Módulo 6 — Fronteira
| Matéria | Peso | Drops | Pré-requisito |
|---|---|---|---|
| **ALN601** Alinhamento e interpretabilidade | 🔴 | [[F8 Alinhamento e interpretabilidade]] | LLM501, RL401 |
| **PES601** Evals e pesquisa | 🟡 | [[F9 Evals e pesquisa]] | LLM501 |
| **TCC** Projeto final | 🟢→🔴 | rodar e entender o `nanochat` **ou** reproduzir um paper da F8 | LLM501, SYS501 |

> [!info] Duração
> 6 módulos × ~12 semanas ≈ **18 meses** num ritmo de 1 drop por dia. Diagnóstico e chefões vencidos cedo encurtam bastante. Depois disso, PES601 vira hábito contínuo.

## 📌 Matrícula atual
Atualize aqui quando trocar de módulo (as IAs leem isto para escolher o drop do dia).

- **Módulo:** 1
- **🔴** EST101 → [[F1 StatQuest]]
- **🟡** COMP101 → MAT101 → [[F0 Base]]
- **🟢** QNT101 → [[Q Trilha Quant]]
