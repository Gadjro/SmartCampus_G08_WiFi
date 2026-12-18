#!/bin/sh
set -eu

# Injecte les mots de passe obligatoirement depuis .env au démarrage (aucun secret en dur)
: "${STUDENT_TEST_PASSWORD:?Variable STUDENT_TEST_PASSWORD manquante dans .env}"
: "${TEACHER_TEST_PASSWORD:?Variable TEACHER_TEST_PASSWORD manquante dans .env}"
: "${ADMIN_TEST_PASSWORD:?Variable ADMIN_TEST_PASSWORD manquante dans .env}"

sed \
  -e "s|__STUDENT_TEST_PASSWORD__|${STUDENT_TEST_PASSWORD}|g" \
  -e "s|__TEACHER_TEST_PASSWORD__|${TEACHER_TEST_PASSWORD}|g" \
  -e "s|__ADMIN_TEST_PASSWORD__|${ADMIN_TEST_PASSWORD}|g" \
  /etc/raddb/mods-config/files/authorize.tpl > /etc/raddb/mods-config/files/authorize

exec freeradius -f -l stdout
