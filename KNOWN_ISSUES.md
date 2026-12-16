# Limits and unresolved issues

GitHub authentication is intentionally deferred. Two simulated providers share one WSL VM, CPU, clock and physical machine. Results cannot establish geographic redundancy or sea-link performance. Windows Python is separate from Ubuntu. Run lab commands in Ubuntu.

WSL can shut down after its last active client exits. Docker's default always-restart policy brought containers back without veth links. The lab now sets restart-policy no. Keep a WSL session open or use a single run. If stopped, use og.py down followed by up. Containerlab Linux nodes are privileged. Only run the pinned trusted image and reviewed config.
FRR on this WSL kernel logs unsupported link settings and disables MPLS. IPv4 unicast is tested. No MPLS dependency.
