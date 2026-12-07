#!/bin/bash
# Envoie la recopie (ou la DA 54) sur le volume du service Railway, par paquets d'environ 300 Mo.
#   DEPOT_TOKEN=… ancien-site/deployer.sh https://xxx.up.railway.app [dossier] [--pages]
#   dossier : ancien-site/site.nosync par défaut ; --pages : seulement les pages et le thème (sans wp-content/uploads)
set -euo pipefail
URL=${1:?adresse du service Railway}; DIR=${2:-$(dirname "$0")/site.nosync}; PAGES=${3:-}
[ "${2:-}" = "--pages" ] && { DIR=$(dirname "$0")/site.nosync; PAGES=--pages; }
: "${DEPOT_TOKEN:?DEPOT_TOKEN manquant}"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
python3 - "$DIR" "$TMP" "$PAGES" <<'PY'
import os, sys
d, tmp, pages = sys.argv[1], sys.argv[2], sys.argv[3] == '--pages'
lots, cur, taille = [], [], 0
for r, ds, fs in os.walk(d):
    ds.sort()
    for f in sorted(fs):
        if f.endswith('.part') or f == '.DS_Store': continue
        p = os.path.relpath(os.path.join(r, f), d)
        if pages and '/wp-content/uploads/' in '/' + p: continue
        cur.append(p); taille += os.path.getsize(os.path.join(r, f))
        if taille > 300e6: lots.append(cur); cur, taille = [], 0
if cur: lots.append(cur)
for i, l in enumerate(lots): open(os.path.join(tmp, 'lot%03d' % i), 'w').write('\n'.join(l) + '\n')
print(len(lots), 'paquets')
PY
# _hotes.json en dernier : le site ne change de mode qu'une fois tout envoyé
for L in "$TMP"/lot*; do
  grep -v '^_hotes\.json$' "$L" > "$L.f" || true
  n=$(wc -l < "$L.f"); echo "$(basename "$L") : $n fichiers"
  tar -C "$DIR" -cf - -T "$L.f" | curl -sS --fail-with-body --retry 3 -X PUT --data-binary @- \
    -H "Authorization: Bearer $DEPOT_TOKEN" -H 'Content-Type: application/x-tar' "$URL/_depot"
done
[ -f "$DIR/_hotes.json" ] && tar -C "$DIR" -cf - _hotes.json | curl -sS --fail-with-body -X PUT --data-binary @- \
  -H "Authorization: Bearer $DEPOT_TOKEN" -H 'Content-Type: application/x-tar' "$URL/_depot"
echo "fini : $URL"
