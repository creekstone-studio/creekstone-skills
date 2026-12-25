#!/usr/bin/env python3
"""ip-cidr-calc: offline CIDR arithmetic, containment, overlap and summarization."""
import argparse
import ipaddress
import json
import sys


def parse_net(s):
    try:
        return ipaddress.ip_network(s, strict=False)
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser(description="CIDR arithmetic and overlap analysis")
    ap.add_argument("networks", nargs="+", help="CIDR blocks or IP addresses")
    ap.add_argument("--contains", help="check whether all networks are contained in this CIDR")
    ap.add_argument("--split", type=int, help="split each network into 2^n equal subnets")
    ap.add_argument("--overlap", action="store_true", help="report pairwise overlaps")
    ap.add_argument("--summarize", action="store_true", help="merge adjacent/overlapping networks")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    nets = [parse_net(x) for x in args.networks]
    bad = [x for x, n in zip(args.networks, nets) if n is None]
    if bad:
        print("invalid network: " + ", ".join(bad), file=sys.stderr)
        return 2
    parent = parse_net(args.contains) if args.contains else None
    if args.contains and parent is None:
        print("invalid --contains CIDR: " + args.contains, file=sys.stderr)
        return 2
    if args.split is not None and (args.split < 0 or args.split > 16):
        print("--split must be between 0 and 16", file=sys.stderr)
        return 2
    out = dict(networks=[dict(cidr=str(n), version=n.version, addresses=n.num_addresses,
                              network=str(n.network_address), broadcast=str(n.broadcast_address),
                              mask=str(n.netmask)) for n in nets])
    findings = []
    if parent:
        out["contains_check"] = dict(parent=str(parent), results=[
            dict(network=str(n), contained=parent.supernet_of(n) or parent == n) for n in nets])
        for n in nets:
            if not (parent.supernet_of(n) or parent == n):
                findings.append(dict(code="I001", severity="HIGH",
                                     message=f"{n} is not contained in {parent}"))
    if args.split is not None:
        out["subnets"] = {str(n): [str(s) for s in n.subnets(prefixlen_diff=args.split)]
                          for n in nets}
    if args.overlap:
        pairs = []
        for i in range(len(nets)):
            for j in range(i + 1, len(nets)):
                if nets[i].version == nets[j].version and nets[i].overlaps(nets[j]):
                    start = max(nets[i].network_address, nets[j].network_address)
                    end = min(nets[i].broadcast_address, nets[j].broadcast_address)
                    inter = ", ".join(str(x) for x in ipaddress.summarize_address_range(start, end))
                    pairs.append(dict(a=str(nets[i]), b=str(nets[j]), intersection=inter,
                                      contained=nets[i].subnet_of(nets[j]) or nets[j].subnet_of(nets[i])))
                    findings.append(dict(code="I002", severity="MEDIUM",
                                         message=f"overlap {nets[i]} & {nets[j]} = {inter}"))
        out["overlaps"] = pairs
    if args.summarize:
        v4 = [n for n in nets if n.version == 4]
        v6 = [n for n in nets if n.version == 6]
        out["summarized"] = [str(x) for x in ipaddress.collapse_addresses(v4)] + \
                            [str(x) for x in ipaddress.collapse_addresses(v6)]
    out["findings"] = findings
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"networks={len(nets)} findings={len(findings)}")
        for n in out["networks"]:
            print(f"  {n['cidr']} mask={n['mask']} addresses={n['addresses']} "
                  f"range={n['network']}..{n['broadcast']}")
        if "summarized" in out:
            print("  summarized: " + ", ".join(out["summarized"]))
        if args.split is not None:
            for k, subs in out["subnets"].items():
                print(f"  {k} -> {len(subs)} subnets: {', '.join(subs[:8])}")
        for f in findings:
            print(f"  [{f['severity']}] {f['code']} {f['message']}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
