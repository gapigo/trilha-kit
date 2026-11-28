---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, aprender, referencia]
---
# Método e evidências (por que treinamos assim)

Versão para ele ler, com diagrama: `900 IA/Materiais/Trilha IA/01 Método.md`.

## O que a pesquisa sustenta → como usamos
| Evidência | Uso no sistema |
|---|---|
| **Testar-se** (*retrieval practice*) e **espaçar** (*spacing*): únicas técnicas de "alta utilidade" em Dunlosky et al. (2013); reler e grifar = baixa | chefões, perguntas de lembrança, Anki (FSRS) |
| **Productive failure** — tentar antes da instrução melhora o entendimento (Sinha & Kapur 2021, 53 estudos); exige algum conhecimento prévio | passo 🧗 Tentar 5 min antes de ver |
| **Worked examples** e **expertise reversal** (Kalyuga 2007): exemplo resolvido ajuda o iniciante e atrapalha o avançado; fazer *fading* | copiar digitando no começo; chefão vencido → menos exemplo, mais criação |
| **ICAP** (Chi & Wylie 2014): interativo > construtivo > ativo > passivo | 🗣️ ele explica para a IA, que critica |
| **Drawing effect** (Wammes, Meade & Fernandes 2016): desenhar o conceito melhora a memória; qualidade do desenho não importa | ✏️ desenho em toda página (papel + foto ou Excalidraw) |
| **Dual coding**: palavra + imagem juntas | página = desenho + 3 linhas dele |
| **Interleaving**: alternar tipos de problema ajuda a escolher a ferramenta | rodízio de 3 matérias por semana |
| **Implementation intentions** (Gollwitzer & Sheeran 2006, d ≈ 0,65) | gatilho "quando X, então 1 drop"; drop diário às 9h |
| **Gamificação**: efeito modesto (Sailer & Homner 2020, g ≈ 0,49 cognitivo), melhor com narrativa e componente social | XP, chefões, mostrar página para alguém |
| **Papel × teclado** quase não importa (Urry 2021); revisar as notas é o que rende (Flanigan & Kiewra 2024); notas guiadas ajudam (Konrad 2009) | skill `lousa`: modo por momento, lousa = nota guiada para copiar; detalhes em `lousa/referencias/evidencias.md` |
| **Mitos**: estilos de aprendizagem (Pashler et al. 2008) e MBTI como preditor | preferência visual = motivação, não "estilo" |

## Fontes
- Dunlosky et al. 2013 — https://www.aft.org/ae/fall2013/dunlosky
- Pashler et al. 2008 — https://pubmed.ncbi.nlm.nih.gov/26162104/
- Sinha & Kapur 2021 — https://phys.org/news/2021-09-productively-wiser.html
- Sailer & Homner 2020 — https://link.springer.com/article/10.1007/s10648-019-09498-w
- Kalyuga 2007 — https://www.uky.edu/~gmswan3/EDC608/Kalyuga2007_Article_ExpertiseReversalEffectAndItsI.pdf
- Chi & Wylie 2014 — https://csi.asu.edu/wp-content/uploads/2018/01/ChiWylie2014ICAP.pdf
- Gollwitzer & Sheeran 2006 — https://www.socmot.uni-konstanz.de/publications/implementation-intentions-and-goal-achievement-meta-analysis-effects-and-processes
- Anki FSRS — https://docs.ankiweb.net/faqs/what-spaced-repetition-algorithm
- NotebookLM para estudo — https://blog.google/technology/google-labs/notebooklm-student-features/

## Papel de cada agente
| Agente | Papel |
|---|---|
| Copilot do Obsidian | onde ele faz as aulas (comandos /Próximo drop, /Fechar drop, /Chefão); só leitura |
| Claude Code | monta e ajusta trilhas, motor e skills; marca itens com `trilha tick` |
| Hermes + DeepSeek | drop diário no Telegram; trabalho em lote barato |
| omp + DeepSeek | par de programação: dicas, não soluções |
| NotebookLM | transforma fontes (inclusive vídeos do YouTube) em podcast, mind map e quiz |
| Anki / AnkiDroid | repetição espaçada dos cards que ele escreve |
