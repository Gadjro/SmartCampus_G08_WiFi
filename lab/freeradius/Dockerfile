FROM freeradius/freeradius-server:latest-alpine

COPY clients.conf /etc/raddb/clients.conf
COPY users /etc/raddb/mods-config/files/authorize.tpl
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 1812/udp 1813/udp
ENTRYPOINT ["/entrypoint.sh"]
