#!/usr/bin/env bash
# Baixa o KaTeX usado pela lousa para web/vendor/katex (fica fora do git: o minificado dispara o git-guarda).
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
(cd "$tmp" && npm pack katex@0.16.47 --silent >/dev/null && tar xzf katex-*.tgz)
mkdir -p web/vendor/katex/fonts
cp "$tmp"/package/dist/katex.min.{js,css} web/vendor/katex/
cp "$tmp"/package/dist/fonts/*.woff2 web/vendor/katex/fonts/
echo "KaTeX em web/vendor/katex"
