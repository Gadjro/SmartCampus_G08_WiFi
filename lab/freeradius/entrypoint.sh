#!/bin/sh
set -eu

# Injecte les mots de passe obligatoirement depuis .env au démarrage (aucun secret en dur)
: "${RADIUS_SHARED_SECRET:?Variable RADIUS_SHARED_SECRET manquante dans .env}"
: "${STUDENT_TEST_PASSWORD:?Variable STUDENT_TEST_PASSWORD manquante dans .env}"
: "${TEACHER_TEST_PASSWORD:?Variable TEACHER_TEST_PASSWORD manquante dans .env}"
: "${ADMIN_TEST_PASSWORD:?Variable ADMIN_TEST_PASSWORD manquante dans .env}"

sed "s|__RADIUS_SHARED_SECRET__|${RADIUS_SHARED_SECRET}|g" \
  /etc/raddb/clients.conf.tpl > /etc/raddb/clients.conf
chmod 640 /etc/raddb/clients.conf

sed \
  -e "s|__STUDENT_TEST_PASSWORD__|${STUDENT_TEST_PASSWORD}|g" \
  -e "s|__TEACHER_TEST_PASSWORD__|${TEACHER_TEST_PASSWORD}|g" \
  -e "s|__ADMIN_TEST_PASSWORD__|${ADMIN_TEST_PASSWORD}|g" \
  /etc/raddb/mods-config/files/authorize.tpl > /etc/raddb/mods-config/files/authorize

chmod 640 /etc/raddb/mods-config/files/authorize

# Copie des certificats PKI montés avec permissions sécurisées pour FreeRADIUS
if [ -d /etc/raddb/certs/upl ]; then
  mkdir -p /etc/raddb/certs
  cp /etc/raddb/certs/upl/ca.pem /etc/raddb/certs/ca.pem
  cat /etc/raddb/certs/upl/server.key /etc/raddb/certs/upl/server.pem > /etc/raddb/certs/server.pem
  cp /etc/raddb/certs/upl/server.key /etc/raddb/certs/server.key
  chmod 640 /etc/raddb/certs/ca.pem /etc/raddb/certs/server.pem /etc/raddb/certs/server.key
fi

exec radiusd -f -l stdout
