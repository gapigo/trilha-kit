---
autor: ia
cssclasses: [ia]
fontes: []
name: digitalizar
description: Onde achar o desenho ou a página do caderno que o aluno digitalizou (foto ou PDF do celular) e como ligá-la à nota dele. Use quando ele disser "digitalizei", "desenhei", "fotografei o caderno", "veja meu desenho", "está no OneDrive/OneSync", ou quando uma etapa da aula pedir o desenho (✏️) ou a foto do caderno.
metadata:
  copilot-enabled-agents: claude
---

# Digitalizar — onde procurar o desenho dele

> Leia `sobre-mim` (seção de materiais) para o caminho exato no app do celular dele.

## Onde procurar (nesta ordem)
0. **A pasta de scans do celular, se o `sobre-mim` indicar uma** (o app de scanner salva lá, em PDF). Liste os arquivos mais novos dela com o mesmo `find` abaixo. PDF: leia o arquivo, que você vê as páginas.
1. **Pasta de anexos do vault: `Files/`** (em `.obsidian/app.json` → `attachmentFolderPath`). É para lá que a digitalização deve ir.
   Arquivos mais recentes primeiro, das últimas 24 h:
   ```bash
   find "<vault>/Files" -type f -mmin -1440 \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.pdf' -o -iname '*.heic' \) -printf '%TY-%Tm-%Td %TH:%TM  %p\n' | sort -r | head
   ```
2. O resto do vault, com o mesmo `find` em `<vault>` (às vezes o arquivo vai para a pasta da nota aberta).
3. A sincronização pode atrasar alguns minutos. Se não achar nada, espere 1–2 min e procure de novo **uma vez**.

## Se não achou
O computador só baixa a pasta do vault. Se ele salvou em outra pasta da nuvem (raiz, "Documentos"), o arquivo não chega aqui.
**Não procure fora do vault nem na nuvem.** Diga em 2 linhas como corrigir:
- No celular, abra o app de nuvem, **entre na pasta `Files` do vault** e mova a digitalização para lá. Ou digitalize de novo já dentro dela: o app salva na pasta que estiver aberta.
- Enquanto isso a aula segue: ele pode colar a imagem no chat ou descrever o desenho.

## Achou: ligue à nota dele (ele mesmo faz)
- Mostre o nome do arquivo e peça para ele embutir no caderno da aula, na seção ✏️: `![[nome-do-arquivo.jpg]]`.
  Imagem embutida numa nota com `drops` conta como prova ✏️ **desenho** no app `trilha`.
- Sugira renomear com o ID do drop (`1.1a histogramas.jpg`), para achar fácil depois.
- Olhe a imagem (leia o arquivo) e comente o desenho como professor: o que está certo e o que falta. Não redesenhe por ele.
