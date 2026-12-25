#!/usr/bin/env python3
"""Explain HTTP status codes with retry, caching and troubleshooting guidance.

Read-only, offline, Python standard library only.
Exit codes: 0 all codes known, 1 unknown/unassigned code, 2 usage error.
"""
import argparse
import json
import sys

# code: (name, retryable, cacheable_by_default, guidance)
CODES = {
    100: ("Continue", False, False, "Client should proceed to send the request body."),
    101: ("Switching Protocols", False, False, "Server is switching protocols, typically WebSocket upgrade."),
    102: ("Processing", False, False, "WebDAV: server has accepted the request and is still working."),
    103: ("Early Hints", False, False, "Preliminary headers; wait for the final response."),
    200: ("OK", False, True, "Request succeeded; check the response body for the actual payload."),
    201: ("Created", False, False, "Resource created; check the Location header for its URL."),
    202: ("Accepted", False, False, "Queued for async processing; poll the status endpoint."),
    203: ("Non-Authoritative Information", False, True, "Returned by a proxy that modified the response."),
    204: ("No Content", False, True, "Success with empty body; do not try to parse JSON."),
    205: ("Reset Content", False, False, "Client should reset the document view or form state."),
    206: ("Partial Content", False, True, "Range request succeeded; verify Content-Range."),
    207: ("Multi-Status", False, False, "WebDAV batch response; inspect per-item status codes."),
    208: ("Already Reported", False, False, "WebDAV member already reported in an earlier response."),
    226: ("IM Used", False, True, "Server applied instance manipulations to the representation."),
    300: ("Multiple Choices", False, False, "Several representations exist; choose one or check Location."),
    301: ("Moved Permanently", False, True, "Update bookmarks and links to the Location URL."),
    302: ("Found", False, False, "Temporary redirect; follow Location but keep future requests on this URL."),
    303: ("See Other", False, False, "Redirect to a GET URL after a POST/PUT; do not repeat the write."),
    304: ("Not Modified", False, True, "Cached copy is still valid; serve it without a body."),
    305: ("Use Proxy", False, False, "Deprecated; resource must be accessed through a proxy."),
    307: ("Temporary Redirect", False, False, "Redirect preserving method and body; safe to retry verbatim."),
    308: ("Permanent Redirect", False, True, "Redirect preserving method and body; update stored links."),
    400: ("Bad Request", False, False, "Malformed syntax or invalid parameters; fix the client request, do not retry blindly."),
    401: ("Unauthorized", False, False, "Authentication missing or invalid; refresh credentials or send Authorization."),
    402: ("Payment Required", False, False, "Reserved for payment/quota gating; check billing state."),
    403: ("Forbidden", False, False, "Authenticated but not permitted; check roles, scopes or IP allowlist."),
    404: ("Not Found", False, False, "Resource does not exist or is hidden; verify the path and identifiers."),
    405: ("Method Not Allowed", False, False, "Check the Allow header for supported HTTP methods."),
    406: ("Not Acceptable", False, False, "No representation matches Accept headers; relax Accept."),
    407: ("Proxy Authentication Required", False, False, "Supply Proxy-Authorization credentials."),
    408: ("Request Timeout", True, False, "Server timed out waiting; safe to retry with backoff for idempotent calls."),
    409: ("Conflict", False, False, "State conflict, e.g. duplicate key or version mismatch; re-read then retry once."),
    410: ("Gone", False, False, "Resource is permanently removed; do not retry or keep the link."),
    411: ("Length Required", False, False, "Add a Content-Length header."),
    412: ("Precondition Failed", False, False, "ETag/If-Match precondition failed; re-fetch current version."),
    413: ("Payload Too Large", False, False, "Shrink the body or upload in chunks."),
    414: ("URI Too Long", False, False, "Move query parameters to the request body or shorten the path."),
    415: ("Unsupported Media Type", False, False, "Check Content-Type against what the server accepts."),
    416: ("Range Not Satisfiable", False, False, "Requested byte range is outside the resource; check Content-Range."),
    417: ("Expectation Failed", False, False, "Server cannot satisfy an Expect header; remove it."),
    418: ("I'm a teapot", False, False, "Apr 1 easter egg (RFC 2324); treat as a client error."),
    421: ("Misdirected Request", True, False, "Server is not authoritative for this host/SNI; check virtual host and retry."),
    422: ("Unprocessable Content", False, False, "Syntax is fine but semantic validation failed; inspect field errors."),
    423: ("Locked", False, False, "WebDAV resource is locked; wait or unlock."),
    424: ("Failed Dependency", False, False, "A prior dependent operation failed; fix that first."),
    425: ("Too Early", True, False, "Server refuses to risk replaying a request; retry later."),
    426: ("Upgrade Required", False, False, "Switch to the protocol named in the Upgrade header (usually TLS)."),
    428: ("Precondition Required", False, False, "Add an If-Match or similar precondition header."),
    429: ("Too Many Requests", True, False, "Rate limited; honour Retry-After and use exponential backoff with jitter."),
    431: ("Request Header Fields Too Large", False, False, "Trim cookies or custom headers."),
    451: ("Unavailable For Legal Reasons", False, False, "Legal block; do not work around it."),
    500: ("Internal Server Error", True, False, "Unhandled server exception; retry with backoff and check server logs."),
    501: ("Not Implemented", False, False, "Server does not support this method or feature."),
    502: ("Bad Gateway", True, False, "Upstream returned garbage or refused connection; retry with backoff."),
    503: ("Service Unavailable", True, False, "Temporary overload or maintenance; honour Retry-After."),
    504: ("Gateway Timeout", True, False, "Upstream took too long; retry idempotent calls and inspect slow dependencies."),
    505: ("HTTP Version Not Supported", False, False, "Downgrade or upgrade the HTTP version."),
    506: ("Variant Also Negotiates", False, False, "Transparent content negotiation misconfiguration on the server."),
    507: ("Insufficient Storage", True, False, "Server is out of space; retry after storage is freed."),
    508: ("Loop Detected", False, False, "Server detected an infinite request loop, e.g. WebDAV bindings."),
    510: ("Not Extended", False, False, "Server requires an extension not present in the request."),
    511: ("Network Authentication Required", False, False, "Captive portal; authenticate to the network before retrying."),
}


def category(code):
    return f"{code // 100}xx"


def explain(code):
    if code not in CODES:
        return {"code": code, "known": False, "category": category(code)}
    name, retryable, cacheable, hint = CODES[code]
    return {"code": code, "known": True, "category": category(code), "name": name,
            "retryable": retryable, "cacheable_by_default": cacheable, "guidance": hint}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("codes", nargs="*", type=int, help="HTTP status codes to explain")
    ap.add_argument("--list", action="store_true", help="list all known codes")
    ap.add_argument("--category", help="filter --list by 1xx..5xx")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.list:
        codes = [c for c in sorted(CODES) if not args.category or category(c) == args.category]
        items = [explain(c) for c in codes]
        unknown = []
    else:
        if not args.codes:
            ap.error("provide at least one status code or --list")
        items = [explain(c) for c in args.codes]
        unknown = [c for c in args.codes if c not in CODES]
    out = {"count": len(items), "unknown": unknown, "statuses": items}
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        for it in items:
            if not it["known"]:
                print(f"{it['code']}  UNKNOWN / unassigned {it['category']}")
                continue
            flags = ("retryable" if it["retryable"] else "no-auto-retry") + \
                    (", cacheable" if it["cacheable_by_default"] else "")
            print(f"{it['code']}  {it['name']}  [{it['category']} | {flags}]")
            print(f"   -> {it['guidance']}")
    return 1 if unknown else 0


if __name__ == "__main__":
    sys.exit(main())
