#!/bin/bash
# Télécharge les fichiers de production/medias.tsv dans production/medias.nosync/<www|pro>/wp-content/…
# Reprend là où il s'est arrêté (fichiers déjà présents ignorés). Échecs : production/medias-echecs.tsv
cd "$(dirname "$0")"
: > medias-echecs.tsv
dl() {
  h="$1"; p="$2"; dest="medias.nosync/$h$p"
  [ -s "$dest" ] && return 0
  mkdir -p "$(dirname "$dest")"
  url="https://$h.planete-bordeaux.fr$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$p")"
  code=$(curl -s -L --retry 2 --max-time 180 -A "Mozilla/5.0 (migration Planete Bordeaux)" -o "$dest.part" -w "%{http_code}" "$url")
  if [ "$code" = "200" ] && [ -s "$dest.part" ]; then mv "$dest.part" "$dest"; else rm -f "$dest.part"; printf '%s\t%s\t%s\n' "$h" "$p" "$code" >> medias-echecs.tsv; fi
}
export -f dl
tr '\t\n' '\0\0' < medias.tsv | xargs -0 -n 2 -P 6 bash -c 'dl "$0" "$1"'
echo "fini : $(find medias.nosync -type f ! -name '*.part' | wc -l) fichiers, $(du -sh medias.nosync | cut -f1), échecs $(wc -l < medias-echecs.tsv)"
