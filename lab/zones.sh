# Sourced by boot.sh only on the access router and test client.
# One network namespace represents five test interfaces at this site.
octet=1
[ "$ROLE" = pc ] && octet=10
for tag in $ZONES; do
    dev="eth1.$tag"
    vrf="zone$tag"
    table=$((1000 + tag))
    ip link add link eth1 name "$dev" type vlan id "$tag"
    if [ "$tag" != 50 ]; then
        ip link add "$vrf" type vrf table "$table"
        ip link set "$vrf" up
        ip link set "$dev" master "$vrf"
        ip addr add "10.$SITE.$tag.$octet/24" dev "$dev"
    fi
    ip link set "$dev" up
    ip -6 addr add "fd71:6f67:$SITE:$tag::$octet/64" dev "$dev" nodad
    if [ "$tag" != 50 ]; then
        if [ "$ROLE" = pc ]; then
            ip route add default via "10.$SITE.$tag.1" dev "$dev" table "$table"
            ip -6 route add default via "fd71:6f67:$SITE:$tag::1" dev "$dev" table "$table"
        else
            # Stop Linux rule evaluation from falling through into the IT table.
            ip route add unreachable default table "$table"
            ip -6 route add unreachable default table "$table"
        fi
    fi
    if [ "$ROLE" = lan ]; then
        # The kernel looks up local addresses before VRF routes. Filter at ingress.
        tc qdisc add dev "$dev" clsact
        ingress() { tc filter add dev "$dev" ingress "$@"; }
        if [ "$tag" != 50 ]; then
            ingress protocol ip pref 10 flower dst_ip "10.$SITE.$tag.1/32" action pass
            ingress protocol ip pref 20 flower action drop
            ingress protocol ipv6 pref 30 flower dst_ip "fd71:6f67:$SITE:$tag::1/128" action pass
            ingress protocol ipv6 pref 40 flower ip_proto icmpv6 type 135 action pass
            ingress protocol ipv6 pref 41 flower ip_proto icmpv6 type 136 action pass
            # Split the same deny policy by ICMPv6 type for accurate probe accounting.
            ingress protocol ipv6 pref 42 flower ip_proto icmpv6 type 128 action drop
            ingress protocol ipv6 pref 43 flower ip_proto icmpv6 type 133 action drop
            ingress protocol ipv6 pref 44 flower ip_proto icmpv6 type 143 action drop
            ingress protocol ipv6 pref 50 flower action drop
        else
            for isolated in 10 20 30 40; do
                ingress protocol ip pref 10 flower dst_ip "10.$SITE.$isolated.0/24" action drop
                ingress protocol ipv6 pref 20 flower dst_ip "fd71:6f67:$SITE:$isolated::/64" action drop
            done
        fi
    fi
done
if [ "$ROLE" = pc ]; then
    ip -6 route replace default via "fd71:6f67:$SITE:50::1" dev eth1.50
    cp /og-lease.sh /tmp/og-lease
    chmod 700 /tmp/og-lease
    exec udhcpc -f -i eth1.50 -s /tmp/og-lease -t 6 -T 2 -A 3
fi

tc qdisc replace dev eth1.10 root tbf rate 10mbit burst 32kb latency 50ms
apk verify /dnsmasq.apk >/dev/null
tar -xzf /dnsmasq.apk -C /tmp usr/sbin/dnsmasq
# FRR takes ownership of the IT LAN address when it reads the generated config.
# Bind to the VLAN only. No DNS forwarding or external upstreams.
addr="10.$SITE.50.10"
/tmp/usr/sbin/dnsmasq --conf-file=/dev/null --interface=eth1.50 --except-interface=lo \
    --bind-dynamic --no-hosts --no-resolv --no-poll --local=/og.test/ \
    --host-record=ship.it.og.test,10.1.50.10 --host-record=hq.it.og.test,10.100.50.10 \
    --dhcp-range="$addr,$addr,255.255.255.0,4h" --dhcp-authoritative \
    --dhcp-leasefile=/tmp/og.leases --pid-file=/tmp/og-dns.pid --user=nobody --group=nobody
