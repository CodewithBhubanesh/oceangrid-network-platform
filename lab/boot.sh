#!/bin/sh
# The image's tini entrypoint runs this inside one isolated namespace.
set -eu
ulimit -n 4096
ip link set lo up
for i in $(seq 1 "$PORT_COUNT"); do
    tries=0
    until [ -e "/sys/class/net/eth$i" ]; do
        tries=$((tries+1))
        [ "$tries" -lt 600 ] || { echo "missing eth$i" >&2; exit 1; }
        sleep .1
    done
    ip link set "eth$i" up
done
if [ -n "${SITE:-}" ]; then
    . /og-zones.sh
fi
if [ "$ROLE" = pc ]; then
    ip addr replace "$ADDRESS" dev eth1
    ip route replace default via "$GATEWAY"
    exec sleep infinity
fi
case "$ROLE" in
    edge) daemons="bgpd ospfd" ;;
    lan)  daemons="ospfd" ;;
    a|b|bgp)  daemons="bgpd" ;;
    *) exit 2 ;;
esac
for daemon in $daemons; do
    sed -i "s/^$daemon=no/$daemon=yes/" /etc/frr/daemons
done
cp /og-frr.conf /etc/frr/frr.conf
touch /etc/frr/vtysh.conf
chown frr:frr /etc/frr/frr.conf
chmod 640 /etc/frr/frr.conf
exec /usr/lib/frr/docker-start
