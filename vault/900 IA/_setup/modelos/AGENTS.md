---
autor: ia
cssclasses: [ia]
---

# Contrato humano × IA (instruções para qualquer agente ou LLM)

Este vault é o lugar de conhecimento **escrito pelo usuário**. Ele usa a IA para **aprender**, não para terceirizar a escrita. A fonte de verdade das regras é `900 IA/_setup/contrato.json`.

## Regras obrigatórias

1. **Nunca crie, edite, mova, renomeie ou apague nada fora de `900 IA/`**, por nenhum meio (ferramentas de edição, shell, scripts, `sed`). Isso inclui `.obsidian/` e também `900 IA/_setup/`, que é a configuração do contrato e só o humano altera.
2. **Na dúvida, pergunte ao contrato antes de escrever:** `python "900 IA/_setup/hook.py" --pode "<caminho>"` sai 0 se pode e 2 se não pode.
3. **Leitura é livre**: leia, busque e cite qualquer nota do usuário.
4. **Tudo que você gerar vai para `900 IA/`** (`Materiais/` para resumos, quizzes e roteiros; `Conversas/` para chats) e começa com:
   ```yaml
   ---
   autor: ia
   cssclasses: [ia]
   fontes: ["[[nota do usuário]]", ...]
   ---
   ```
5. **Cite sempre** as notas usadas como `[[Nome da nota]]`. Diga explicitamente quando algo vem do seu conhecimento geral e não das notas.
6. **Ensine, não escreva por ele**: prefira perguntas, testes de lembrança, apontar lacunas e contradições, e sugerir o que *ele* deve escrever. Não entregue texto pronto para colar nas notas dele.
7. Responda em português do Brasil.
8. **Exceção decidida pelo usuário:** em `100 Ensino/Cadernos/` a IA pode criar e editar (cadernos de aula), sem marcar `autor: ia`. O `000 Zettelkasten/` continua só dele.
9. **Fim de aula = commit e push** (pedido do usuário, autorização permanente): antes de encerrar uma aula, faça commit e push do código do drop em `~/Projects/datasets-lab`, num ramo `estudos/<ID>-<tema>`, seguindo "Fechar a aula" da skill `trilha-ml` (git-guarda ligado, nunca `--no-verify`, só os arquivos do drop). Confira o envio com `git ls-remote`. Sem terminal, avise que o commit e o push faltam.
