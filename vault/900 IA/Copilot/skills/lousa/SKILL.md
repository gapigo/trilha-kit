---
autor: ia
cssclasses: [ia]
fontes: []
name: lousa
description: Diz ONDE o aluno anota cada momento da aula (só ler, caderno à mão, digitar no Obsidian, digitar código no notebook, de cabeça, respiro) e monta a LOUSA — uma página HTML editorial em papel pontilhado com o resumo do que ele acabou de assistir, esquemas em SVG para copiar no caderno, fórmulas em LaTeX para digitar no Obsidian e código para digitar no notebook. Use ao preparar ou conduzir uma aula, quando ele perguntar "anoto isso?", "onde eu anoto?", pedir um resumo para copiar, um "quadro"/"lousa" de um vídeo, aula, paper ou capítulo, ou disser que quer um momento de fixação/cópia.
metadata:
  copilot-enabled-agents: claude
---

# Lousa — onde anotar e o que copiar

> Fonte única: `900 IA/Copilot/skills/lousa/` no vault (link em `~/.claude/skills/lousa`).
> Evidência e o porquê de cada regra: `referencias/evidencias.md`. Leia também `sobre-mim` e `aprender`.

## Por que existe
Ele aprende **fazendo muito de uma coisa** (100 sites copiados à mão = arcabouço). Copiar é o "trabalho braçal de fixação"
dele: pausa ativa entre os momentos de pensar duro, e o Obsidian ficando "preenchidinho" dá prazer e volta para revisão.
A pesquisa diz que o ganho maior das notas vem de **revisá-las** e de **gerar** algo (explicar, desenhar, completar), não do meio
(papel ou teclado). Então: a cópia é bem-vinda, mas cada cópia termina com algo dele.

## Os 6 modos (todo momento da aula tem um)
| Modo | Onde | Quando usar | Regra |
|---|---|---|---|
| 📖 **Só ler** | — | durante o vídeo/leitura; textos de ligação | **Não anotar enquanto assiste.** Pausa e volta, mas a cópia é depois, na lousa (evita nota palavra por palavra) |
| ✍️ **Caderno** | caderno pontilhado, canetas coloridas | esquemas, setas, gráficos, geometria, árvores, fluxos | Copia devagar, com cores. Depois foto (OneDrive → Digitalizar, salvando na pasta `Files` do vault; skill `digitalizar`) embutida na página → conta como ✏️ desenho no `trilha` |
| ⌨️ **Obsidian** | caderno da aula em `100 Ensino/Cadernos/` (o permanente vai no fim para `000 Zettelkasten/`) | fórmulas em LaTeX, definições, lacunas | **Digita, não cola.** LaTeX sempre digitado. Lacunas completadas com as palavras dele |
| 💻 **Notebook** | `~/Projects/datasets-lab` | código curto que vale ter nos dedos | Digita linha por linha e roda; depois muda 1 coisa (🔧) |
| 🧠 **De cabeça** | — (fala com o professor) | prever, explicar, lembrar no fim | Lousa escondida. É o momento de pensar duro |
| ☕ **Respiro** | sem tela | depois de um bloco pesado; no meio de lousa longa (> 10 min) | 2 min de olhos fechados. Opcional, sem culpa |

**Ritmo de uma aula:** 🧠 prever → 💻 tentar → 📖 ver → 📜 lousa (✍️ ⌨️ 💻) → ☕ → 💻 hackear → 🧠 explicar → ⌨️ caderno → 🗃️ fixar no Zettelkasten + cards.
Pensar duro e copiar se alternam; nunca dois blocos de 🧠 longos seguidos sem um de cópia ou respiro entre eles.

**Caderno ou Obsidian? (regra de bolso)**
- Tem **forma** (desenho, seta, eixo, matriz desenhada, árvore)? → ✍️ caderno.
- Tem **símbolo exato** (fórmula, definição formal)? → ⌨️ Obsidian em LaTeX (e, se quiser, também no caderno).
- É **código**? → 💻 notebook (no Obsidian só um trecho de 1–3 linhas, se for a ideia central).
- É **ligação/contexto**? → 📖 só ler. Não vale a tinta.
- É **ideia em palavras**? → ⌨️ Obsidian, *com as palavras dele* (lacuna), nunca frase pronta.

## A lousa (página HTML)
O resumo do que ele acabou de ver, como o quadro de um professor: 3–5 seções, ~10–15 min de cópia, cada bloco com o selo do modo,
caixinha "copiei" (barra de progresso — o prazer do preenchido), fórmulas renderizadas com o LaTeX ao lado para digitar,
código sem seleção (para não colar), cronômetro no respiro e perguntas de lembrança no fim.

- **No fluxo da aula:** o app `trilha` gera sozinho depois do preparo da aula (Claude CLI, mesmo modelo de `modelo_aula`;
  desligue com `lousa_auto: false` em `~/.config/trilha/config.yaml`). Link na nota da aula, etapa 📜 Lousa.
- **Na mão:** `trilha lousa ID` (abre; gera se não existir) · `trilha lousa ID --gerar` (refaz).
- **Qualquer conteúdo fora da trilha** (vídeo, paper, capítulo): escreva o JSON abaixo num arquivo e rode
  `trilha lousa caminho/nome.json` — copia para `900 IA/Lousas/` e abre em `http://127.0.0.1:7531/lousa/<nome>`.
- Arquivos: JSON em `900 IA/Lousas/<trilha>-<ID>.json` (IA só escreve na zona dela). O HTML é renderizado pelo motor
  (`~/Projects/trilha/lousa.py`): o agente escreve **só o JSON**.

### Formato do JSON
```json
{
  "titulo": "NumPy: o shape manda", "subtitulo": "1 frase de efeito",
  "materia": "Python para dados", "drop": "0.1", "tempo_min": 12,
  "fonte": {"titulo": "NumPy — absolute basics", "url": "https://..."},
  "pagina": "000 Zettelkasten/Numpy.md",
  "secoes": [{"titulo": "...", "intro": "opcional", "blocos": [
    {"tipo": "texto",   "md": "curto; aceita **negrito**, *itálico*, `código`, $x^2$, [link](https://...)"},
    {"tipo": "ideia",   "md": "a frase que vale a aula"},
    {"tipo": "esquema", "svg": "<svg viewBox='0 0 640 240'>…</svg>", "legenda": "…", "passos": ["1º …", "2º …"]},
    {"tipo": "formula", "latex": "\\bar{x}=\\frac{1}{n}\\sum_i x_i", "legenda": "…", "explica": "cada símbolo"},
    {"tipo": "codigo",  "lang": "python", "codigo": "…", "legenda": "…"},
    {"tipo": "passos",  "itens": ["…"]},
    {"tipo": "lacunas", "itens": ["O eixo que passo no `axis` é o que ___."]},
    {"tipo": "respiro", "segundos": 120},
    {"tipo": "lembrar", "itens": ["pergunta"], "respostas": ["resposta curta"]}
  ]}]
}
```
Modo padrão por tipo: texto/ideia → 📖 · esquema/passos → ✍️ · formula/lacunas → ⌨️ · codigo → 💻 · lembrar → 🧠 · respiro → ☕.
Troque com `"modo": "ler|caderno|obsidian|notebook|cabeca|respiro"` (ex.: uma fórmula curta para o caderno).

### SVG dos esquemas (vai ser copiado à mão)
- `viewBox` largura 640, altura 160–360, sem width/height; ≤ 30 elementos; desenhável em 2–4 min.
- Classes de caneta (o CSS colore): `t` tinta azul · `v` caneta vermelha · `l` lápis tracejado · `f` marca-texto amarelo ·
  `rot` rótulo manuscrito · `rot-s` rótulo pequeno · `v-fill`/`t-fill` para pontas de seta. Sem gradiente, sombra, script ou imagem.
- Sempre com `passos` (ordem de desenhar) — é isso que transforma cópia em construção.

### Regras de conteúdo
1. **Resumo do que a fonte mostrou**, na ordem dela; o que vier de conhecimento geral é marcado "(conhecimento geral)".
2. Pouco 📖: ≤ 3 frases por bloco de texto. A lousa é para copiar, não para ler.
3. Toda seção com cópia termina com algo dele: uma lacuna, um "mude 1 coisa" ou uma pergunta 🧠.
4. Código ≤ 12 linhas por bloco; fórmula com "explica" (o que é cada símbolo).
5. Fecha com 🧠 "lembrar" (2–3 perguntas com resposta escondida) — é o teste de lembrança, a técnica mais forte.
6. Contrato do vault: a lousa é da IA; a página dele continua sendo dele. Nada de texto pronto para colar na página dele.

## Para o professor (Copilot) durante a aula
- Em cada etapa, diga **onde anotar** com o emoji do modo ("agora ✍️ no caderno: o esquema da seção 2").
- Durante o 📺 Ver: "só assiste; a cópia vem na lousa". Se ele quiser anotar mesmo assim, ok, mas no caderno e só palavras-chave.
- Se ele travar, cansar ou disser "minha cabeça fritou", ofereça cópia (✍️ ou 💻) como pausa ativa ou ☕, e volte ao 🧠 depois.
- Ele pergunta "anoto isso?" → responda com o modo e o porquê em 1 linha, pela regra de bolso.
