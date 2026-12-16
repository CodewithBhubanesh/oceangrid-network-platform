# Packet path and address plan

```text
                                     +-- wan-a AS65101 --+
ship-pc -- ship-lan -- ship-edge ----+                   +---- hq-edge -- hq-lan -- hq-pc
                                     +-- wan-b AS65102 --+
          OSPF area 0    AS65001          eBGP                AS65000   OSPF area 0
```

Each site is an independent OSPF domain. Only the access router attaches to the client LAN. The edge learns it over a point-to-point adjacency and originates that exact prefix into eBGP with network import checking. A site only admits the other site's authorized LAN. Each provider accepts only the respective origin and exports only to the opposite site. The two edges prefer A by local preference 200 over 100 on B. Each edge redistributes only the remote LAN into its own OSPF domain. No default route on routers and no transit between providers via a customer.

| Allocation | Rule |
|---|---|
| Site S | Ships 1–5, HQ 100, DC 110. IPv4 10.S.0.0/16, private AS 65000+S for ships, 65000 at HQ. Reserve AS 65200–65299 for DC |
| Services | 10.S.V.0/24 for VLAN V, gateway .1, test client .10. Passenger 10, crew 20, administration 30, billing 40, IT 50. Start with IT |
| IPv6 plan | fd71:6f67:S:V::/64 using site and VLAN labels as hex digits, gateway ::1 |
| Site uplinks | 10.253.0.0/31 ship, 10.253.0.2/31 HQ. Edge uses even, access odd |
| WAN A | 10.254.0.0/31 ship and 10.254.0.2/31 HQ |
| WAN B | 10.254.0.4/31 ship and 10.254.0.6/31 HQ |
| Expansion | Additional ships reserve separate /28 blocks in 10.254.0.0/16 and 10.253.0.0/16. Reserve 10.252.0.0/16 for DC fabrics and 10.255.0.0/16 for router IDs |

The site edge always holds the even WAN address. The providers hold odd addresses. Router IDs are identifiers, never advertised as client space. The ship-side A link is the primary fault domain. There is one edge and one access router per site, so neither chassis redundancy nor a measured maritime circuit is implied.
