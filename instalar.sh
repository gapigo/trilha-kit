#!/usr/bin/env bash
# Instala o kit da trilha: vault modelo do Obsidian + plugins + app `trilha` + skills para a IA.
# Uso: ./instalar.sh [pasta do vault]   (padrão: ~/Obsidian/Trilha). Nunca sobrescreve um vault que já existe.
set -euo pipefail
KIT="$(cd "$(dirname "$0")" && pwd)"
VAULT="${1:-$HOME/Obsidian/Trilha}"
VAULT="$(mkdir -p "$VAULT" && cd "$VAULT" && pwd)"
ok() { printf '  ✓ %s\n' "$1"; }

echo "1/6 Vault em $VAULT"
if [ -e "$VAULT/.obsidian" ] || [ -n "$(ls -A "$VAULT" 2>/dev/null)" ]; then
  echo "  a pasta não está vazia — não copio nada por cima (apague ou escolha outra pasta)"
else
  cp -a "$KIT/vault/." "$VAULT/"
  find "$VAULT" -name .gitkeep -delete
  ok "vault copiado"
fi

echo "2/6 Plugins do Obsidian (código baixado do GitHub de cada um)"
python3 "$KIT/scripts/baixar-plugins.py" "$VAULT" || echo "  ⚠️ instale os que faltarem pelo Obsidian"

echo "3/6 App trilha"
if ! command -v uv >/dev/null; then
  echo "  instalando uv (gerenciador de Python)…"; curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi
if command -v npm >/dev/null; then (cd "$KIT/app" && bash scripts/baixar-vendor.sh >/dev/null) && ok "KaTeX da lousa"
else echo "  (sem npm: a lousa mostra as fórmulas sem formatar; instale Node.js e rode app/scripts/baixar-vendor.sh)"; fi
mkdir -p "$HOME/.local/bin"
cat > "$HOME/.local/bin/trilha" <<EOF
#!/usr/bin/env bash
exec "\$(command -v uv || echo \$HOME/.local/bin/uv)" run --quiet --script "$KIT/app/trilha.py" "\$@"
EOF
chmod +x "$HOME/.local/bin/trilha"; ok "comando trilha em ~/.local/bin"

echo "4/6 Config em ~/.config/trilha"
mkdir -p "$HOME/.config/trilha"
if [ -f "$HOME/.config/trilha/config.yaml" ]; then echo "  já existe — mantive"
else
  sed -e "s|^vault: .*|vault: $VAULT|" -e "s|^vault_nome: .*|vault_nome: $(basename "$VAULT")|" \
      "$KIT/config.exemplo.yaml" > "$HOME/.config/trilha/config.yaml"; ok "config criada"
fi
[ -f "$HOME/.config/trilha/.env" ] || { printf 'DEEPSEEK_API_KEY=\n' > "$HOME/.config/trilha/.env"; chmod 600 "$HOME/.config/trilha/.env"; }

echo "5/6 Skills para a IA (Claude Code e compatíveis)"
mkdir -p "$HOME/.claude/skills"
for s in aprender trilha-ml lousa sobre-mim obsidian-markdown; do
  alvo="$HOME/.claude/skills/$s"
  if [ -e "$alvo" ]; then echo "  = $s (já existe)"; else ln -s "$VAULT/900 IA/Copilot/skills/$s" "$alvo"; ok "$s"; fi
done

echo "6/6 Contrato humano × IA"
python3 "$VAULT/900 IA/_setup/setup.py" --somente vault,claude || echo "  ⚠️ rode depois: python3 \"$VAULT/900 IA/_setup/setup.py\""

cat <<EOF

Pronto. Falta só o que é seu (veja o README, seção "Depois de instalar"):
  • Obsidian: abra a pasta $VAULT como vault e confie nos plugins
  • Copilot do Obsidian: escolha a IA e ponha a chave
  • Anki: instale o Anki e o add-on AnkiConnect (2055492159)
  • Tutor do app: ponha a chave em ~/.config/trilha/.env   (DEEPSEEK_API_KEY=...)
  • Seu nome em ~/.config/trilha/config.yaml (aluno:)
Depois: rode  trilha  e abra http://127.0.0.1:7531
EOF
