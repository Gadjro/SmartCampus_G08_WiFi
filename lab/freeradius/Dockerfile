FROM alpine:3.20

RUN apk add --no-cache freeradius freeradius-eap freeradius-radclient

COPY clients.conf /etc/raddb/clients.conf.tpl
COPY users /etc/raddb/mods-config/files/authorize.tpl
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 1812/udp 1813/udp
ENTRYPOINT ["/entrypoint.sh"]
