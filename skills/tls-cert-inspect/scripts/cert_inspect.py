#!/usr/bin/env python3
"""tls-cert-inspect: offline PEM X.509 certificate inspector using only the standard library."""
import argparse
import base64
import datetime as dt
import json
import re
import sys
from pathlib import Path

OID_NAMES = {
    "1.2.840.113549.1.1.1": "rsaEncryption",
    "1.2.840.10045.2.1": "id-ecPublicKey",
    "1.2.840.113549.1.1.5": "sha1WithRSAEncryption",
    "1.2.840.113549.1.1.11": "sha256WithRSAEncryption",
    "1.2.840.113549.1.1.12": "sha384WithRSAEncryption",
    "1.2.840.113549.1.1.13": "sha512WithRSAEncryption",
    "1.2.840.10045.4.1": "ecdsa-with-SHA1",
    "1.2.840.10045.4.3.2": "ecdsa-with-SHA256",
    "1.2.840.10045.4.3.3": "ecdsa-with-SHA384",
    "1.2.840.10045.4.3.4": "ecdsa-with-SHA512",
    "1.3.101.112": "Ed25519",
    "1.3.101.113": "Ed448",
    "2.5.29.17": "subjectAltName",
    "2.5.29.19": "basicConstraints",
    "2.5.29.14": "subjectKeyIdentifier",
    "2.5.29.35": "authorityKeyIdentifier",
    "2.5.4.3": "CN",
    "2.5.4.6": "C",
    "2.5.4.10": "O",
}
WEAK_SIG = {"sha1WithRSAEncryption", "ecdsa-with-SHA1", "md5WithRSAEncryption"}


def tlv(buf, pos):
    if pos + 2 > len(buf):
        raise ValueError("truncated DER")
    tag = buf[pos]
    p = pos + 1
    length = buf[p]
    p += 1
    if length & 0x80:
        n = length & 0x7F
        if n == 0 or n > 4 or p + n > len(buf):
            raise ValueError("bad DER length")
        length = int.from_bytes(buf[p:p + n], "big")
        p += n
    if p + length > len(buf):
        raise ValueError("truncated DER value")
    return tag, buf[p:p + length], p + length


def children(buf):
    out, p = [], 0
    while p < len(buf):
        tag, val, p = tlv(buf, p)
        out.append((tag, val))
    return out


def oid(raw):
    vals = [raw[0] // 40, raw[0] % 40]
    n = 0
    for b in raw[1:]:
        n = (n << 7) | (b & 0x7F)
        if not (b & 0x80):
            vals.append(n)
            n = 0
    return ".".join(str(v) for v in vals)


def der_time(raw):
    s = raw.decode("ascii")
    if s.endswith("Z"):
        s = s[:-1]
    if len(s) == 12:  # YYMMDDHHMMSS
        year = int(s[:2])
        year += 2000 if year < 50 else 1900
        s = str(year) + s[2:]
    return dt.datetime.strptime(s, "%Y%m%d%H%M%S").replace(tzinfo=dt.timezone.utc)


def name_parts(raw):
    parts = []
    for tag, rdn in children(raw):
        seq = children(rdn)[0] if tag == 0x31 and children(rdn) else (tag, rdn)
        for attr, val in children(seq[1]):
            if attr == 0x06:
                key = OID_NAMES.get(oid(val), oid(val))
                parts.append(key)
            elif attr in (0x0C, 0x13, 0x16) and parts:
                parts[-1] += "=" + val.decode("utf-8", "replace")
    return ", ".join(parts)


def pem_blocks(text):
    return re.findall(r"-----BEGIN CERTIFICATE-----(.*?)-----END CERTIFICATE-----", text, re.S)


def parse_cert(der, label="<cert>"):
    _, cert, _ = tlv(der, 0)
    top = children(cert)
    if len(top) < 3:
        raise ValueError("invalid certificate sequence")
    tbs = children(top[0][1])
    sig_alg_oid = oid(children(top[1][1])[0][1])
    sig_alg = OID_NAMES.get(sig_alg_oid, sig_alg_oid)
    # TBSCertificate has a fixed field order per RFC 5280
    idx = 0
    fields = {}
    if idx < len(tbs) and tbs[idx][0] == 0xA0:  # version [0] EXPLICIT
        fields["version"] = int.from_bytes(children(tbs[idx][1])[0][1], "big") + 1
        idx += 1
    if idx >= len(tbs) or tbs[idx][0] != 0x02:
        raise ValueError("missing serialNumber")
    fields["serial"] = tbs[idx][1].hex()[:32]
    idx += 1
    if idx + 4 >= len(tbs):
        raise ValueError("truncated tbsCertificate")
    fields["signature"] = OID_NAMES.get(oid(children(tbs[idx][1])[0][1]),
                                        oid(children(tbs[idx][1])[0][1]))
    idx += 1
    fields["issuer"] = name_parts(tbs[idx][1])
    idx += 1
    v = children(tbs[idx][1])
    fields["not_before"] = der_time(v[0][1])
    fields["not_after"] = der_time(v[1][1])
    idx += 1
    fields["subject"] = name_parts(tbs[idx][1])
    idx += 1
    spki = children(tbs[idx][1])
    alg = oid(children(spki[0][1])[0][1])
    bits = spki[1][1]
    key_bits = None
    if alg == "1.2.840.113549.1.1.1":  # rsaEncryption
        rsa_seq = children(bits[1:])
        if rsa_seq:
            rsa = children(rsa_seq[0][1])
            if rsa:
                key_bits = int.from_bytes(rsa[0][1], "big").bit_length()
    elif alg == "1.2.840.10045.2.1":  # id-ecPublicKey
        curve = oid(children(spki[0][1])[1][1])
        key_bits = {"1.2.840.10045.3.1.7": 256, "1.3.132.0.34": 384,
                    "1.3.132.0.35": 521}.get(curve)
    fields["key_alg"] = OID_NAMES.get(alg, alg)
    fields["key_bits"] = key_bits
    idx += 1
    fields["sans"] = []
    fields["is_ca"] = None
    while idx < len(tbs) and tbs[idx][0] == 0xA3:  # extensions [3]
        ext = children(children(tbs[idx][1])[0][1])
        for etag, ev in ext:
            items = children(ev)
            eoid = oid(items[0][1])
            raw = items[-1][1]
            if eoid == "2.5.29.17":
                inner = children(raw)
                buf = inner[0][1] if len(inner) == 1 and inner[0][0] == 0x30 else raw
                p = 0
                while p < len(buf):
                    gtag, gval, p = tlv(buf, p)
                    if gtag == 0x82:
                        fields["sans"].append("DNS:" + gval.decode("ascii", "replace"))
                    elif gtag == 0x87:
                        if len(gval) == 4:
                            fields["sans"].append("IP:" + ".".join(map(str, gval)))
                        elif len(gval) == 16:
                            fields["sans"].append("IP:" + ":".join(
                                f"{int.from_bytes(gval[i:i+2], 'big'):x}" for i in range(0, 16, 2)))
            elif eoid == "2.5.29.19":
                bc = children(raw)
                fields["is_ca"] = any(c[0] == 0x01 and c[1] == b"\xff" for c in bc)
        idx += 1
    fields["sig_alg"] = sig_alg
    fields["label"] = label
    return fields


def inspect(info, now):
    findings = []
    code = lambda c, sev, msg: findings.append(dict(code=c, severity=sev, message=msg,
                                                    subject=info.get("subject", "")))
    if info["not_after"] < now:
        code("T001", "HIGH", f"expired at {info['not_after'].isoformat()}")
    elif (info["not_after"] - now).days <= 30:
        code("T002", "MEDIUM", f"expires in {(info['not_after'] - now).days} days")
    if info["not_before"] > now:
        code("T003", "HIGH", f"not valid before {info['not_before'].isoformat()}")
    if info["sig_alg"] in WEAK_SIG or "sha1" in info["sig_alg"].lower() or "md5" in info["sig_alg"].lower():
        code("T004", "HIGH", f"weak signature algorithm {info['sig_alg']}")
    bits = info.get("key_bits")
    if bits is not None and bits < 2048 and info.get("key_alg") == "rsaEncryption":
        code("T005", "HIGH", f"RSA key too short: {bits} bits")
    if not info.get("sans"):
        code("T006", "MEDIUM", "no subjectAltName extension (modern clients ignore CN)")
    if info.get("subject") and info.get("subject") == info.get("issuer"):
        code("T007", "LOW", "self-signed certificate")
    return findings


def main():
    ap = argparse.ArgumentParser(description="Offline PEM certificate inspector")
    ap.add_argument("paths", nargs="+", help="PEM certificate files or directories")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--now", help="override current UTC time (ISO date, e.g. 2026-12-25)")
    args = ap.parse_args()
    now = dt.datetime.fromisoformat(args.now).replace(tzinfo=dt.timezone.utc) if args.now else dt.datetime.now(dt.timezone.utc)
    files = []
    for p in args.paths:
        q = Path(p)
        if q.is_dir():
            files.extend(sorted(x for x in q.rglob("*") if x.is_file()))
        elif q.is_file():
            files.append(q)
        else:
            print(f"file not found: {p}", file=sys.stderr)
            return 2
    certs, findings = [], []
    for f in files:
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            print(f"read error: {e}", file=sys.stderr)
            return 2
        for i, block in enumerate(pem_blocks(text), 1):
            try:
                der = base64.b64decode("".join(block.split()), validate=True)
                info = parse_cert(der, f"{f.name}#{i}")
            except (ValueError, KeyError, IndexError) as e:
                findings.append(dict(code="T000", severity="HIGH", file=str(f),
                                     message=f"unparseable DER certificate: {e}"))
                continue
            info["file"] = str(f)
            findings.extend(inspect(info, now))
            info["not_before"] = info["not_before"].isoformat()
            info["not_after"] = info["not_after"].isoformat()
            certs.append(info)
    report = dict(files=len(files), certificates=certs, findings=findings)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"files={report['files']} certificates={len(certs)} findings={len(findings)}")
        for c in certs:
            print(f"  {c['label']}: subject={c.get('subject')} key={c.get('key_alg')}/{c.get('key_bits')} "
                  f"sig={c['sig_alg']} not_after={c['not_after']} sans={len(c.get('sans', []))}")
        for f in findings:
            print(f"  [{f['severity']}] {f['code']} {f.get('subject', f.get('file', ''))} {f['message']}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
