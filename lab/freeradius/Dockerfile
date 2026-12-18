FROM freeradius/freeradius-server:latest-alpine

COPY clients.conf /etc/raddb/clients.conf
COPY users /etc/raddb/mods-config/files/authorize

EXPOSE 1812/udp 1813/udp
CMD ["freeradius", "-f", "-l", "stdout"]
