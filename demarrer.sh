#!/bin/sh
# web : le site · copie : la copie automatique de GitHub · contact : les messages du formulaire
set -e
case "$1" in
  web) mkdir -p /tmp/site && python3 /app/site/construire.py /tmp/site && exec nginx -e /dev/stderr -c /app/nginx.conf -g 'daemon off;' ;;
  copie) exec python3 -u /app/copie/copier.py ;;
  contact) exec python3 -u /app/contact/messages.py ;;
  *) exec "$@" ;;
esac
