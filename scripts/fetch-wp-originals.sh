#!/usr/bin/env bash
# Download the full-size originals of every file in the WordPress media library (122 files, about 47 MB)
# into wp-media-originals/, keeping the uploads/ folder structure. Run this BEFORE WordPress is switched
# off; after that the originals are gone. The site itself does not need them: optimised copies of every
# image used on the pages are already in site/assets/img/.
#
#   bash scripts/fetch-wp-originals.sh
set -euo pipefail
cd "$(dirname "$0")/.."
out="wp-media-originals"
mkdir -p "$out"
# column 3 of docs/wp-media-library.csv is the original URL
tail -n +2 docs/wp-media-library.csv | cut -d, -f3 | while read -r url; do
  [ -z "$url" ] && continue
  rel="${url#*/wp-content/uploads/}"
  mkdir -p "$out/$(dirname "$rel")"
  if [ ! -s "$out/$rel" ]; then
    echo "fetching $rel"
    curl -fsSL --retry 2 -o "$out/$rel" "$url" || echo "  FAILED: $url" >&2
  fi
done
echo "Done. Files are in $out/ (ignored by git; move them wherever you archive assets)."
