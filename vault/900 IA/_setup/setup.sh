#!/bin/sh
# Linux/macOS: sh setup.sh [--check|--desinstalar]
cd "$(dirname "$0")" || exit 1
for py in python3 python; do
  if command -v "$py" >/dev/null 2>&1; then exec "$py" setup.py "$@"; fi
done
echo "Python 3 não encontrado. Instale (python.org ou o gerenciador do sistema) e rode de novo." >&2
exit 1
