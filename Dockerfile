# Site de présentation des maquettes, servi par Caddy sur Railway.
# Seul le dossier maquettes/ est publié : kickoff/, sources/, presentation/
# et archives/ restent dans le dépôt sans être mis en ligne.
FROM caddy:2-alpine
COPY Caddyfile /etc/caddy/Caddyfile
COPY maquettes /srv
RUN printf 'User-agent: *\nDisallow: /\n' > /srv/robots.txt
