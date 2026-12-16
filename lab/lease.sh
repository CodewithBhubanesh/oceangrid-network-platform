#!/bin/sh
set -eu
[ "$interface" = eth1.50 ] || exit 1
case "$1" in
    deconfig) ip -4 addr flush dev "$interface" ;;
    bound|renew)
        [ "$ip/24" = "$ADDRESS" ] || exit 1
        [ "$router" = "$GATEWAY" ] && [ "$dns" = "$GATEWAY" ] || exit 1
        ip addr replace "$ip/24" dev "$interface"
        ip route replace default via "$router" dev "$interface"
        printf '%s %s %s %s\n' "$ip" "$router" "$dns" "$lease" >/tmp/og.lease
        ;;
esac
