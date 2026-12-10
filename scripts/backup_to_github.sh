#!/usr/bin/env bash
# Değişiklikleri commit'leyip GitHub'a gönderir.
# Kullanım: scripts/backup_to_github.sh ["commit mesajı"]
set -euo pipefail

cd "$(dirname "$0")/.."

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "Hata: burası bir git deposu değil."
    exit 1
fi

if [[ -z "$(git status --porcelain)" ]]; then
    echo "Değişiklik yok; yedek gerekmedi."
    exit 0
fi

msg="${1:-Otomatik yedek $(date '+%Y-%m-%d %H:%M')}"
git add -A
git commit -m "$msg"
git push
echo "Yedek tamam: $(git rev-parse --short HEAD)"
