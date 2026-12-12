#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -x "./deno" ]; then
  echo "File deno tidak ditemukan. Silakan unduh ulang bundle aplikasi."
  exit 1
fi

exec ./deno run --allow-all launcher.js
