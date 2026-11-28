---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, modelo]
---
# 📝 Modelo — nota de sessão

> [!info] Como usar — caderno na aula, Zettelkasten só para o permanente
> **Durante a aula** você anota no caderno (`100 Ensino/Cadernos/…/Caderno ID - ….md`, o ▶ Estudar cria o esqueleto). É rascunho: pode ser bagunçado.
> **No fim** (🗃️ Fixar), a ideia que vale guardar vai para o **seu** `000 Zettelkasten/`, a sua wikipédia pessoal (uma ideia por nota, escrita por você). O esqueleto abaixo é dessa nota permanente:
> - **O conceito já tem nota sua?** (ex.: overfitting → uma nota antiga sua sobre o tema) → **enriqueça essa nota** com o que aprendeu e o desenho, e acrescente o código do drop na propriedade `drops`.
> - **Não tem?** Crie uma nota nova pelo esqueleto abaixo e ligue com `[[ ]]` às notas vizinhas.
> - A propriedade `drops` é o que faz a página aparecer no [[02 Painel]].
> O esqueleto é só uma sugestão de ordem: em dia corrido, basta o 🔮, o 🧗 e 3 linhas.

````markdown
---
drops: ["1.1a"]
---
# (nome do conceito, não do drop)

## 🔮 Prever
Meu palpite antes de ver:

## 🧗 Tentar (5 min, sem ajuda)
O que tentei e onde travei:

## 🎬 Ver
Fonte:
A ideia central em 1 frase:

## ⌨️ Copiar → 🔧 Hackear
Notebook: `~/Projects/datasets-lab/notebooks/...`
O que eu mudei e o que aconteceu:

## 🗣️ Explicar
Minha explicação em 3 frases (depois peça crítica à IA):

## 🎨 Desenho
(Excalidraw: Ctrl+P → "Excalidraw: Create new drawing - embed into active document")

## 🃏 Cards
(3 cards no formato do plugin Obsidian_to_Anki, deck "Trilha IA", note type "Basic")
````

> [!warning] Por que o bloco de cards não está pronto aqui
> O plugin Obsidian_to_Anki varre o vault inteiro procurando os marcadores de início e fim de card. Se eu escrevesse um esqueleto de card nesta nota, ele viraria **cards vazios** no seu Anki.
> Formato do card: marcador de início, o tipo na linha seguinte (`Basic` em vez de `Kanji`), depois `Front:` e `Back:`, e o marcador de fim. Para mandar para um deck específico, use a linha de deck alvo do plugin com `Trilha IA` (veja o README do plugin *Obsidian_to_Anki*, seção *Target deck*).
> Obs.: Anki Obsidian - Plugin Tutorial é de outro plugin (Obsidian-Anki-Sync), que não está instalado.

> [!tip] Cards bons em ML
> - Pergunte **por quê** e **quando**, não só **o quê**: "Por que random forest reduz variância?" é melhor que "O que é random forest?".
> - Um card pode ter um desenho seu no verso.
> - Para mandar para o Anki: abra o Anki (com o add-on AnkiConnect) e rode *Obsidian_to_Anki: Scan Vault* no Obsidian.
