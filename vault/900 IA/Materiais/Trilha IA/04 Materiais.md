---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, materiais]
---
# 🎒 Lista de materiais

> [!abstract] Regra
> Compre só o que resolve um atrito que você **já sentiu**. Comece pelo essencial (barato), crie o hábito por ~4 semanas, e só então suba de nível. Preços são faixas aproximadas — confira antes de comprar.

## ✏️ Desenhar: papel primeiro

> [!success] Por que papel funciona
> - **Desenhar o que você aprende melhora muito a memória** em comparação a escrever ou reler — o chamado *drawing effect* (Wammes, Meade & Fernandes, 2016). E a **qualidade do desenho não importa**: boneco palito vale.
> - Escrever à mão *vs.* digitar: o famoso estudo de 2014 (Mueller & Oppenheimer) dizia que à mão é melhor, mas replicações posteriores não confirmaram com segurança. O que importa é **processar com as suas palavras**, não o meio.
> - Papel não tem notificação. Menos distração para quem tem atenção curta.

**Fluxo papel → vault (30 segundos):**
1. Desenhe no caderno durante o passo 🎨 do [[01 Método]].
2. No celular, abra um app de scanner (OneDrive → Digitalizar, Google Drive ou Adobe Scan). Ele corta, endireita e melhora o contraste.
3. Salve em a pasta `Files/` do vault com o nome do drop (ex.: `1.5a arvore de decisao.jpg`).
4. No notebook, na sua página: `` — depois que a foto sincronizar com o computador.

> [!tip] Excalidraw continua útil
> Para diagramas de caixas e setas (arquitetura de rede, pipeline), o Excalidraw no teclado e mouse é rápido. Para curvas, intuições e "rabiscos de pensar", papel.

## 🛒 Por nível

### 1 · Essencial (≈ R$ 50–120) — compre já
| Item | Para quê |
|---|---|
| **Caderno pontilhado ou quadriculado** (A5 ou A4) | Desenhos, derivações do CS229, gráficos à mão. O pontilhado ajuda a desenhar eixos e matrizes |
| **4 canetas coloridas** (preta + 3 cores) | Codificar ideias por cor: ex. azul = dados, vermelho = erro/gradiente, verde = resultado |
| **Lapiseira + borracha** | Matemática errando sem culpa |
| **AnkiDroid** (grátis, Android) | Revisar cards no celular na fila, no ônibus — é onde a repetição espaçada vira hábito |

### 2 · Recomendado (≈ R$ 80–250) — depois de 2–4 semanas de hábito
| Item | Para quê |
|---|---|
| ✅ **Quadro branco** + marcadores | O melhor objeto para o passo 🗣️ Explicar: você explica em voz alta desenhando, como professor. Ótimo para derivações longas e chefões |
| **Timer físico** (cubo ou de cozinha) | Marcar os 5 min do 🧗 Tentar e os 25 do drop sem pegar o celular |
| **Fone com cancelamento de ruído** | Se o ambiente distrai |

### 3 · Opcional — só se o papel + foto virar atrito real
Ordem de preferência para o seu fluxo:
1. **Tablet Android com caneta** (ex.: linha de entrada com caneta inclusa, ≈ R$ 1.500–2.500): Obsidian e Excalidraw rodam nele, desenha direto na tela, também serve para ler PDFs de livros e papers. ⚠️ Antes, confirme como o seu vault vai sincronizar no Android (o OneDrive não sincroniza pasta do Obsidian sozinho no celular; costuma-se usar o plugin *Remotely Save* ou um app como *FolderSync*).
2. **Mesa digitalizadora com tela** (≈ R$ 1.500+): desenha "na tela", mas fica presa ao notebook.
3. **Mesa digitalizadora sem tela** (≈ R$ 200–500): a mais barata, mas você desenha na mesa olhando para a tela — exige semanas de adaptação. Boa para quem já desenha; para diagramas rápidos costuma atrapalhar. Se for por ela, **Wacom** tem o melhor suporte no Linux.

## 📚 Livros: comprar ou não?
| Livro | Matéria | Precisa comprar? |
|---|---|---|
| ISLP (Introduction to Statistical Learning, Python) | EST301 | Não — grátis em statlearning.com |
| Introduction to Probability (Blitzstein) | PRB201 | Não — grátis em probabilitybook.net |
| Mathematics for Machine Learning | MAT201 | Não — grátis em mml-book.github.io |
| Forecasting: Principles and Practice | QNT501 | Não — grátis em otexts.com/fpp3 |
| Hands-On ML (Géron), ed. PyTorch | ML201, DL301 | **Opcional** — os notebooks são grátis; o livro ajuda se você gosta de ler no papel |
| Fifty Challenging Problems in Probability (Mosteller) | QNT101 | Recomendado — barato e perfeito para drops curtos |
| Green Book (Xinfeng Zhou) | QNT401 | Só no módulo 4 |
| StatQuest Illustrated Guide | EST101 | Opcional — mesmo conteúdo dos vídeos, em quadrinhos |

## 💻 Computação
| Máquina | Use para |
|---|---|
| **Computador sem GPU** | Módulos 1–3 inteiros: scikit-learn, pandas, notebooks, redes pequenas |
| **PC com GPU NVIDIA** (se tiver) | Deep learning (DL301, DL401): PyTorch com CUDA. Peça a um agente para instalar o driver e testar `torch.cuda.is_available()` |
| **Kaggle / Colab** (GPU grátis com limite) | Quando faltar GPU; Kaggle também serve de **portfólio** público |
| GPU alugada por hora | Só nos módulos 4–5, pelo menor tempo possível |
