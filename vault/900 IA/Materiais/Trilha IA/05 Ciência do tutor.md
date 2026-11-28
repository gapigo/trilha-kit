---
autor: ia
cssclasses: [ia]
fontes: ["https://pmc.ncbi.nlm.nih.gov/articles/PMC6831579", "https://bjorklab.psych.ucla.edu/wp-content/uploads/sites/13/2016/07/RBjork_Dunlosky_Kornell_2013.pdf", "https://www.mpg.de/7489988/cogito-study", "https://www.frontiersin.org/articles/10.3389/frai.2020.595627/pdf", "https://pmc.ncbi.nlm.nih.gov/articles/PMC3197786", "https://arxiv.org/abs/2105.15106", "https://github.com/open-spaced-repetition/py-fsrs", "https://blog.duolingo.com/how-duolingo-streak-builds-habit"]
tags: [ia, trilha-ia, tutor, metodo]
---
# 🧪 A ciência por trás do 💬 Tutor do app `trilha`

> [!tip] Em uma frase
> O tutor decide **com você** o que estudar, usando **sinais medidos** (aquecimento, tempo, acertos) em vez de só o seu "acho que estou lerdo", porque humanos oscilam muito e se autoavaliam mal.

## O que a pesquisa diz → o que o app faz
| Achado | Fonte | No app |
|---|---|---|
| Aprende-se mais rápido errando **~15%** (acertando ~85%). Os autores avisam que vale para tarefas simples de certo/errado; trate como princípio, não número exato. | Wilson et al. 2019, *The Eighty Five Percent Rule* ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC6831579)) | 🧪 **Me teste** é adaptativo: 2 acertos rápidos → mais difícil; erro → mais fácil ou dica. |
| A sensação de "já sei" engana (**ilusão de competência**). Testar ensina mais do que parece, e intercalar ajuda mesmo parecendo pior. | Bjork, Dunlosky & Kornell 2013 ([PDF](https://bjorklab.psych.ucla.edu/wp-content/uploads/sites/13/2016/07/RBjork_Dunlosky_Kornell_2013.pdf)); Yan, Bjork & Bjork 2016 | O tutor não confia só no seu relato; no aquecimento, sua sensação (1–5) é guardada **antes** da medida e depois comparada (**calibração**). |
| A performance oscila **mais de momento a momento** do que de dia para dia: dia ruim muitas vezes é "momentos ruins". | Estudo COGITO, Max Planck ([resumo](https://www.mpg.de/7489988/cogito-study)) | ⚡ **Aquecimento de 90 s** mede *agora*, e é comparado com a **sua** linha de base, não com outras pessoas. |
| Um teste de reflexo de 3 min (PVT-B) já detecta cansaço por falta de sono. | Basner et al. 2011 ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3197786)) | 1ª parte do aquecimento: reflexo de 45 s (versão curta, inspirada no PVT; não é o teste validado). |
| Tempo de resposta sozinho **não** diagnostica desinteresse: rápido demais e lento demais podem ser sinais. | Chen et al. 2021, Frontiers in AI ([PDF](https://www.frontiersin.org/articles/10.3389/frai.2020.595627/pdf)) | O tutor recebe "[respondeu em Xs]" e cruza com acerto e aquecimento antes de concluir. |
| *Knowledge tracing*: estimar o que você sabe a partir do histórico de acertos (com tempo de resposta como sinal extra). | Survey de KT ([arXiv 2105.15106](https://arxiv.org/abs/2105.15106)) | Cada resposta do teste vira um registro (conceito, acertou, segundos, dicas) que o tutor lê nas próximas vezes. |
| Sequência (streak) segura hábito por **aversão à perda**; folga flexível motiva mais do que regra rígida. Evidência quase toda da própria Duolingo, não independente. | [Blog Duolingo](https://blog.duolingo.com/how-duolingo-streak-builds-habit) | 🔥 Sequência com **1 dia de folga por semana**; sessão mínima de 6 min para não quebrar. |
| Repetição espaçada moderna (FSRS) é o padrão do Anki. | [py-fsrs](https://github.com/open-spaced-repetition/py-fsrs) | Já está no seu Anki; o app só lê as revisões (prova 🧠). |

## Como usar (atrito mínimo)
1. Abra o app (`trilha`) → **💬 Tutor** → "🗓️ O que estudo hoje?" ou só diga o que quer ("não sei se quero NumPy").
2. Se o tutor oferecer, faça o **⚡ Aquecimento** (90 s). Ele mostra se você está **afiado / normal / abaixo** em relação a você mesmo. Precisa de 3 aquecimentos para calibrar.
3. Clique no botão **▶ Estudar** que o tutor sugerir. O ⏱️ cronômetro liga sozinho e aparece no topo; aos 25 min ele avisa.
4. Ao terminar, marque o item (a caixinha). Isso encerra o cronômetro. Se parar sem terminar, aperte **⏹ Terminei**.
5. Quando quiser medir o que sabe: **🧪 Me teste**.

## Limites honestos
- O aquecimento é um termômetro grosseiro, não um diagnóstico. Ele mede reflexo e conta rápida, não "inteligência".
- Xadrez (Elo) muda devagar: serve como traço de longo prazo, não como sinal do dia. É opcional (`xadrez:` no `~/.config/trilha/config.yaml`).
- Tudo fica só no seu PC (`~/.local/share/trilha/eventos.jsonl`). O DeepSeek recebe o contexto da conversa.
