---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, mapa]
---
# 🗺️ Trilha IA — do "já vi isso" ao nível Anthropic / Jane Street

> [!abstract] Como usar este mapa
> Abra o [[02 Painel]], pegue o **próximo drop** e siga o [[01 Método]]. As fases estão organizadas como **matérias de faculdade com pré-requisitos** na [[03 Grade]] — é por ela que você cursa várias em paralelo. Cada fase tem um **chefão 🐉**: venceu, pula para a próxima. Está fácil? Peça o chefão antes.
> Origem: carrossel de @pirknn (slides 2–6: StatQuest, CS229, Géron, Karpathy, Gabriel Atkin). As fases marcadas ✨ foram acrescentadas para a sua meta.

## 🧭 As duas trilhas

```mermaid
flowchart TD
  F0["F0 ✨ Base<br/>Python · álgebra · cálculo"] --> F1["F1 StatQuest<br/>intuição"]
  F1 --> F2["F2 Géron I + Atkin<br/>usar e praticar"]
  F2 --> F3["F3 CS229<br/>a matemática"]
  F3 --> F4["F4 Géron II<br/>deep learning PyTorch"]
  F4 --> F5["F5 Karpathy<br/>do zero ao GPT"]
  F5 --> F6["F6 ✨ Transformers e LLMs"]
  F6 --> F7["F7 ✨ Escala e sistemas"]
  F7 --> F8["F8 ✨ Alinhamento e interpretabilidade"]
  F8 --> F9["F9 ✨ Evals e pesquisa"]
  F1 --> Q1["Q ✨ Trilha Quant<br/>probabilidade · puzzles · mercados"]
  Q1 --> Q2["Q avançada<br/>Stat 110 · ISL · séries temporais"]
  Q2 -.conecta.-> F3
```

- **Trilha principal (F0 → F9):** engenheiro de IA de pesquisa — o perfil Anthropic.
- **Trilha Quant (Q):** roda **em paralelo** a partir da F1, ~2 drops por semana. Probabilidade, estatística profunda e puzzles — o perfil Jane Street. Ela reforça a F3 (CS229) e vice-versa.

## 🎒 O que você já tem (das suas notas)

> Preenchido no **drop 0.0 (diagnóstico)**: a IA lê as suas notas e lista aqui o que você já viu.
- 

## 🏁 Fases

| Fase | Nota | Duração (~1 drop/dia) | Você sai sabendo… |
|---|---|---|---|
| F0 ✨ | [[F0 Base]] | 2–4 sem | NumPy/pandas sem travar, vetores, derivadas |
| F1 | [[F1 StatQuest]] | 4–6 sem | explicar cada algoritmo clássico com um desenho |
| F2 | [[F2 Géron I + Atkin]] | 6–8 sem | resolver um problema de dados de ponta a ponta sozinho |
| F3 | [[F3 CS229]] | 8–10 sem | derivar a matemática dos modelos |
| F4 | [[F4 Géron II]] | 6–8 sem | treinar redes em PyTorch |
| F5 | [[F5 Karpathy]] | 8–12 sem | escrever e treinar um GPT do zero |
| F6 ✨ | [[F6 Transformers e LLMs]] | 6–8 sem | ler e implementar a arquitetura moderna |
| F7 ✨ | [[F7 Escala e sistemas]] | 6–8 sem | entender GPUs, memória e treino distribuído |
| F8 ✨ | [[F8 Alinhamento e interpretabilidade]] | 8–10 sem | o núcleo da pesquisa da Anthropic |
| F9 ✨ | [[F9 Evals e pesquisa]] | contínua | propor, rodar e avaliar experimentos |
| Q ✨ | [[Q Trilha Quant]] | paralela | probabilidade, estatística e puzzles nível entrevista |
| M ✨ | [[M Cálculo multivariável e otimização]] | 4–6 sem | gradiente, Hessiana, convexidade — base do CS229 |
| Q2 ✨ | [[Q2 Séries temporais e processos estocásticos]] | 6–8 sem | séries temporais e processos estocásticos para quant |
| E ✨ | [[E Econometria e causalidade]] | 4–6 sem | separar correlação de causa: controles, defasagens, FWL, HAC |

> [!info] Sobre os prazos
> São estimativas para ~1 drop por dia. Vencendo chefões cedo, você anda bem mais rápido. Do zero ao fim da F5 é ~1 ano de prática; F6–F9 são o caminho contínuo de quem trabalha na área.

## 🧰 Onde cada coisa mora
- **Código:** `~/Projects/datasets-lab` (uma pasta por fase em `notebooks/`).
- **Suas páginas (o book):** `000 Zettelkasten/`, escritas por você.
- **Registro das sessões:** veja o [[Modelo - Sessão]].
- **Placar e próximo drop:** [[02 Painel]].
- **Grade de matérias:** [[Grade visual.canvas|Grade visual]] (quadro) · [[03 Grade]] (texto) · **Lista de materiais:** [[04 Materiais]].
