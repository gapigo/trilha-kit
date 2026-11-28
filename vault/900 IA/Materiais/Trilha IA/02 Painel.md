---
autor: ia
cssclasses: [ia]
fontes: []
tags: [ia, trilha-ia, painel]
---
# 🎮 Painel

> [!tip] 🗺️ Ver a faculdade inteira, visual: [[Grade visual.canvas|Grade visual]]

> [!quote] Seu gatilho
> *"Quando eu ___________, eu abro este Painel e faço 1 drop."* (preencha no [[01 Método]])

## ▶️ Hoje: próximo drop de cada matéria ativa
Matrícula e rodízio na [[03 Grade]] (Seg/Qua/Sex 🔴 · Ter/Qui 🟡 · Sáb 🟢). Trocou de módulo? Mude os nomes das notas nas 3 consultas abaixo.

**🔴 Intuição de estatística e ML** <small>(EST101)</small>
```dataview
TASK
FROM "900 IA/Materiais/Trilha IA/Fases/F1 StatQuest"
WHERE !completed
LIMIT 1
```

**🟡 Python para dados → Álgebra e cálculo** <small>(COMP101 → MAT101)</small>
```dataview
TASK
FROM "900 IA/Materiais/Trilha IA/Fases/F0 Base"
WHERE !completed
LIMIT 1
```

**🟢 Probabilidade com puzzles** <small>(QNT101)</small>
```dataview
TASK
FROM "900 IA/Materiais/Trilha IA/Fases/Q Trilha Quant"
WHERE !completed
LIMIT 1
```

## 🏆 Placar
Drop = 10 XP · Chefão 🐉 = 100 XP

```dataview
TABLE WITHOUT ID
  file.link AS "Fase",
  length(filter(file.tasks, (t) => t.completed)) + " / " + length(file.tasks) AS "Feitos",
  length(filter(file.tasks, (t) => t.completed AND !contains(t.text, "🐉"))) * 10
    + length(filter(file.tasks, (t) => t.completed AND contains(t.text, "🐉"))) * 100 AS "XP"
FROM "900 IA/Materiais/Trilha IA/Fases"
SORT file.name ASC
```

## 📅 Últimas páginas do book
Suas notas do `000 Zettelkasten/` que têm a propriedade `drops` (novas ou antigas que você enriqueceu — ver [[Modelo - Sessão]]):

```dataview
TABLE WITHOUT ID file.link AS "Página", drops AS "Drops", file.mtime AS "Mexida em"
FROM "000 Zettelkasten"
WHERE drops
SORT file.mtime DESC
LIMIT 14
```

> [!tip] Sequência de dias (streak)
> O plugin **Calendar** (já instalado) mostra um ponto em cada dia com nota. Se quiser contar a sequência automaticamente aqui, ative *Enable JavaScript Queries* nas opções do Dataview e peça à IA o bloco de streak.

## 🅿️ Estacionamento
Recomendações de fora da trilha (rede social, amigo, YouTube). Só entram se a IA tutora aprovar.
- 

## 📓 Diário do tutor
Registro curto que as IAs atualizam a cada sessão (data · o que foi feito · próximo passo).
- 
