# Instruções para a IA que vai instalar este kit

Você está ajudando uma pessoa que **nunca usou Obsidian nem Anki** a montar este sistema de estudo. Fale em português do Brasil, um passo de cada vez, e confirme antes de qualquer coisa que instale programas ou mexa fora desta pasta.

## Instalar
1. Pergunte onde ela quer o vault (padrão `~/Obsidian/Trilha`) e qual o sistema operacional.
2. Linux/macOS: rode `./instalar.sh <pasta>`. Windows: faça os mesmos passos à mão (copiar `vault/`, plugins pelo Obsidian, `uv run --script app/trilha.py serve`, config em `%USERPROFILE%/.config/trilha/config.yaml`).
3. Guie os passos manuais do README ("Depois de instalar"). **Nunca peça para ela colar chaves no chat**: ela mesma as põe no Copilot e em `~/.config/trilha/.env`.
4. Teste: `trilha validar` e `trilha status`. Depois abra o app (`trilha`).
5. Preencha com ela a skill `sobre-mim` (perfil vazio). Pergunte e escreva só o que ela disser, com data.

## Como o sistema funciona (para você não quebrar)
- Leia `vault/AGENTS.md` (o contrato): a IA só escreve em `900 IA/`, e as notas da pessoa são dela.
- Manual do motor e do método: skill `aprender` (`vault/900 IA/Copilot/skills/aprender/SKILL.md`). Trilha de IA: skill `trilha-ml`. Onde anotar cada momento: skill `lousa`.
- Visão geral legível: `TRILHA.md` (gerado). A trilha mora em `vault/900 IA/Materiais/Trilha IA/` (`trilha.yaml` + `Fases/*.md`). Depois de mexer: `trilha validar`.
- O app lê o progresso das notas (`[x]` nas Fases, `drops: ["ID"]` nas notas dela), do Anki e de `~/.local/share/trilha/`. Nada disso vai para o git.

## Privacidade
Se ela versionar o vault ou o app, nunca suba notas pessoais, `.env`, chaves, `~/.local/share/trilha/` nem a coleção do Anki.
