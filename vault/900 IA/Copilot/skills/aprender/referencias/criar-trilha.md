---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, aprender, referencia]
---
# Como criar uma trilha (formato completo)

## Estrutura de pastas
```
900 IA/Trilhas/<Nome da trilha>/        # (a trilha de IA, a primeira, mora em 900 IA/Materiais/Trilha IA/)
├── trilha.yaml                        # estrutura
└── Fases/
    ├── <Matéria A>.md                 # conteúdo + itens
    └── <Matéria B>.md
```
`trilha nova <id> "<Nome>"` cria esse esqueleto.

## `trilha.yaml`
```yaml
id: japones                 # curto, sem espaço; usado em --trilha
nome: "Japonês até o N3"
meta: "ler mangá sem dicionário e passar no JLPT N3"
matricula: [KANA, VOC1]     # até 3 matérias ativas
rodizio: {seg: pesada, ter: media, qua: pesada, qui: media, sex: pesada, sab: leve, dom: livre}
prova:                      # opcional: muda pesos/limiares do placar
  codigo: 0                 # ex.: trilha sem programação → peso 0 e redistribua
  nota: 35
links: {mapa: "900 IA/Trilhas/Japonês até o N3/Mapa.md"}
modulos:
  - nome: "Módulo 1 · Base"
    materias:
      - codigo: KANA        # único na trilha; nunca mostre ao usuário sem o nome
        nome: "Hiragana e katakana"
        emoji: "あ"
        peso: pesada        # pesada | media | leve
        fonte: "Tofugu + Anki"
        nota: "Fases/KANA"  # sem .md, relativo ao trilha.yaml; null se ainda não há itens
        itens: ["*"]        # padrões (fnmatch) de IDs desta matéria; padrão = todos da nota
        requer: []          # códigos de matérias que precisam estar concluídas
```
Várias matérias podem compartilhar uma nota, separando itens por padrão (`["1.*", "chefao-1"]`).
Matéria **concluída** = todos os seus chefões marcados (ou, sem chefão, todos os itens).

## Itens nas notas de fase
Cada item é uma tarefa do Markdown. O **ID é o primeiro trecho em negrito**:
```markdown
- [ ] **1.1** 🎬 Tofugu: hiragana あ–そ → 🛠 escreva cada um 5× no caderno e fotografe
- [ ] **1.2** ⌨️ ... → 🛠 ...
- [ ] 🎲 Drop livre                                   ← ID automático livre:<nota>:<n>
- [ ] 🐉 **Chefão KANA**: leia 20 palavras aleatórias em 1 min   ← ID chefao-KANA
```
- IDs únicos na trilha. Use `fase.número` + letra (`1.1a`) ou `SIGLA.n` (`Q.3`).
- Drop = ~25 min, **verbo de fazer** no fim (🛠). Nunca "assista o curso inteiro".
- Termine cada bloco com um chefão que prove o aprendizado sem consulta (explicar + mini-tarefa).
- Nota de fase começa com frontmatter da IA (`autor: ia`, `cssclasses: [ia]`, `fontes: [...]`) e tem: "Por que", "📺 Fontes" com
  **links verificados**, "🧾 O que tem lá" (bullets curtos, nada denso), "🎯 Drops".

## Como as provas se ligam aos itens (o que pedir para ELE fazer)
- **Nota:** na página dele (em `000 Zettelkasten/`), propriedade `drops: ["1.1", "1.2"]`.
- **Desenho:** embutir a foto/Excalidraw na página (`![[1.1 kana.jpg]]`).
- **Código:** nome do arquivo começando pelo ID (`1.1-...ipynb`) ou `# drop: 1.1` no início.
- **Anki:** cards escritos na própria página no formato do Obsidian_to_Anki (como os kanjis dele); depois de sincronizar,
  o plugin grava `<!--ID: ...-->` e o motor acha os cards e as revisões.

## Checklist antes de entregar
- [ ] `trilha validar` sem erros e sem "itens sem matéria".
- [ ] Toda matéria tem nome amigável e emoji; pré-requisitos fazem sentido.
- [ ] Matrícula com no máximo 3 matérias, pesos diferentes.
- [ ] Links das fontes conferidos (não invente URL).
- [ ] Abriu `trilha` e mostrou para ele.
