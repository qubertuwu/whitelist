#!/usr/bin/env python3
"""Gh0st_WhiteList — subscription builder.

Collects VPN configs listed in ``scripts/sources.txt``, verifies that every
node accepts a TCP connection, drops dead / duplicate nodes and publishes:

* ``list.txt``    — the subscription itself
* ``status.json`` — live statistics used by the README badges and the site

No third-party dependencies: any Python >= 3.9 can run it.
"""

from __future__ import annotations

import base64
import json
import re
import socket
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_FILE = ROOT / "scripts" / "sources.txt"
LIST_FILE = ROOT / "list.txt"
STATUS_FILE = ROOT / "status.json"

BRAND = "Gh0st_WhiteList"
REPO_URL = "https://github.com/qubertuwu/whitelist"
TELEGRAM_URL = "https://t.me/whitelistGh0st"

PROTOCOLS = ("vless", "vmess", "trojan", "ss")
TIMEOUT = 2.5  # seconds per TCP probe
WORKERS = 120  # concurrent probes
MIN_NODES = 10  # refuse to publish a nearly empty list
MAX_NODES = 500  # keep the subscription light for mobile clients
MAX_PER_ENDPOINT = 10  # cap spam from a single host:port, keep fp/alpn variants

USER_AGENT = "Gh0st-WhiteList/2.0 (+https://github.com/qubertuwu/whitelist)"
FETCH_TIMEOUT = 30
FETCH_RETRIES = 2

FLAG_RE = re.compile("[\U0001F1E6-\U0001F1FF]{2}")
SCHEME_RE = re.compile(r"^(?:vless|vmess|trojan|ss)://", re.IGNORECASE)
IPV6_RE = re.compile(r"@\[([0-9A-Fa-f:.]+)\]:(\d{1,5})")
HOSTPORT_RE = re.compile(r"@([A-Za-z0-9._-]+):(\d{1,5})")


# --------------------------------------------------------------------------- #
# fetching
# --------------------------------------------------------------------------- #
def load_sources() -> list[str]:
    """Read source URLs, ignoring blank lines and ``#`` comments."""
    if not SOURCES_FILE.exists():
        sys.exit(f"[fatal] missing source list: {SOURCES_FILE}")

    sources = []
    for raw in SOURCES_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            sources.append(line)
    return sources


def fetch(url: str) -> str:
    """Download ``url`` with a couple of retries; return '' on failure."""
    last_error = "unknown error"
    for attempt in range(1, FETCH_RETRIES + 1):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=FETCH_TIMEOUT) as response:
                return response.read().decode("utf-8", errors="replace")
        except Exception as exc:  # noqa: BLE001 - network errors are diverse
            last_error = str(exc)
            print(f"  ! attempt {attempt}/{FETCH_RETRIES} failed: {last_error}")
            time.sleep(attempt)
    print(f"  ! giving up on {url}")
    return ""


# --------------------------------------------------------------------------- #
# parsing
# --------------------------------------------------------------------------- #
def b64_decode(value: str) -> str | None:
    """Decode base64 that may be missing padding or be URL-safe."""
    value = value.strip().replace("-", "+").replace("_", "/")
    value += "=" * (-len(value) % 4)
    try:
        return base64.b64decode(value).decode("utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        return None


def decode_vmess(payload: str) -> dict | None:
    plain = b64_decode(payload)
    if not plain:
        return None
    try:
        data = json.loads(plain)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def parse_node(link: str) -> tuple[str, int, str] | None:
    """Return (host, port, original_name) or None when the link is unusable."""
    link = link.strip()
    if not SCHEME_RE.match(link):
        return None

    scheme, _, body = link.partition("://")
    scheme = scheme.lower()

    name = ""
    if "#" in body:
        body, _, fragment = body.partition("#")
        name = urllib.parse.unquote(fragment)

    if scheme == "vmess":
        data = decode_vmess(body)
        if not data:
            return None
        try:
            host = str(data.get("add") or "").strip()
            port = int(data.get("port"))
        except (TypeError, ValueError):
            return None
        name = str(data.get("ps") or name)
        return (host, port, name) if host and 0 < port < 65536 else None

    # ss:// may be fully base64-encoded: ss://<b64>#name
    if scheme == "ss" and "@" not in body:
        decoded = b64_decode(body)
        if decoded:
            body = decoded

    match = IPV6_RE.search(body) or HOSTPORT_RE.search(body)
    if not match:
        return None

    host, port_raw = match.group(1), match.group(2)
    try:
        port = int(port_raw)
    except ValueError:
        return None
    if not host or not 0 < port < 65536:
        return None
    return host, port, name


def extract_flag(name: str) -> str:
    found = FLAG_RE.findall(name or "")
    return found[0] if found else "🌐"


def rename_node(link: str, index: int, flag: str) -> str:
    """Rebuild a link with a uniform, readable display name."""
    pretty = f"{flag} {BRAND} #{index}"

    if link.startswith("vmess://"):
        data = decode_vmess(link[len("vmess://") :])
        if not data:
            return link
        data["ps"] = pretty
        encoded = base64.b64encode(
            json.dumps(data, ensure_ascii=False).encode("utf-8")
        ).decode("ascii")
        return f"vmess://{encoded}"

    base = link.split("#", 1)[0]
    return f"{base}#{urllib.parse.quote(pretty)}"


# --------------------------------------------------------------------------- #
# probing
# --------------------------------------------------------------------------- #
def probe(link: str, host: str, port: int) -> tuple[str, str, int, int] | None:
    """TCP-connect to the node; return (link, host, port, latency_ms) or None."""
    started = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=TIMEOUT):
            latency = int((time.perf_counter() - started) * 1000)
    except OSError:
        return None
    return link, host, port, latency


# --------------------------------------------------------------------------- #
# output
# --------------------------------------------------------------------------- #
def write_status(nodes, candidates: int, sources: int) -> dict:
    protocols: dict[str, int] = {}
    for link, _, _, _ in nodes:
        scheme = link.split("://", 1)[0].lower()
        protocols[scheme] = protocols.get(scheme, 0) + 1

    latencies = [latency for _, _, _, latency in nodes]
    status = {
        "count": len(nodes),
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "avg_ping": round(sum(latencies) / len(latencies)) if latencies else 0,
        "fastest_ping": min(latencies) if latencies else 0,
        "protocols": dict(sorted(protocols.items())),
        "candidates": candidates,
        "sources": sources,
    }
    STATUS_FILE.write_text(
        json.dumps(status, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return status


def write_subscription(nodes) -> None:
    header = [
        f"# profile-title: 🏳️ {BRAND} 🏳️",
        f"# profile-web-page: {REPO_URL}",
        f"# support-url: {TELEGRAM_URL}",
        "# profile-update-interval: 1",
        "# subscription-userinfo: upload=0; download=0; "
        "total=854347202560000; expire=0",
        f"# nodes: {len(nodes)} | updated: {datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC}",
    ]
    body = [
        rename_node(link, index, flag)
        for index, (link, flag, _, _) in enumerate(nodes, 1)
    ]
    LIST_FILE.write_text("\n".join(header + [""] + body) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- #
# pipeline
# --------------------------------------------------------------------------- #
def main() -> int:
    sources = load_sources()
    print(f"[1/4] sources: {len(sources)}")

    candidates: list[str] = []
    for url in sources:
        print(f"  · {url}")
        text = fetch(url)
        found = [
            line.strip() for line in text.splitlines() if SCHEME_RE.match(line.strip())
        ]
        print(f"    {len(found)} links")
        candidates.extend(found)

    # keep order but drop exact duplicates
    candidates = list(dict.fromkeys(candidates))
    print(f"[2/4] candidates: {len(candidates)}")

    parsed: list[tuple[str, str, int]] = []
    names: dict[str, str] = {}
    seen_links: set[str] = set()
    for link in candidates:
        node = parse_node(link)
        if not node or link in seen_links:
            continue
        host, port, name = node
        seen_links.add(link)
        parsed.append((link, host, port))
        names[link] = name

    print(f"    configs to probe: {len(parsed)}")

    print(f"[3/4] probing {len(parsed)} nodes with {WORKERS} workers…")
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results = [r for r in pool.map(lambda n: probe(*n), parsed) if r]

    # fastest first, then at most MAX_PER_ENDPOINT configs per host:port
    results.sort(key=lambda r: r[3])
    unique: list[tuple[str, str, int]] = []
    per_endpoint: dict[tuple[str, int], int] = {}
    for link, host, port, latency in results:
        key = (host.lower(), port)
        if per_endpoint.get(key, 0) >= MAX_PER_ENDPOINT:
            continue
        per_endpoint[key] = per_endpoint.get(key, 0) + 1
        unique.append((link, host, latency))

    print(
        f"    alive: {len(results)} | endpoints: {len(per_endpoint)}"
        f" | kept: {len(unique)}"
    )

    if len(unique) < MIN_NODES:
        print(
            f"[fatal] only {len(unique)} working nodes (< {MIN_NODES}). "
            "Refusing to overwrite the published list.",
            file=sys.stderr,
        )
        return 1

    unique = unique[:MAX_NODES]
    nodes = [
        (link, extract_flag(names.get(link, "")), host, latency)
        for link, host, latency in unique
    ]

    write_subscription(nodes)
    status = write_status(nodes, len(candidates), len(sources))

    print(f"[4/4] published {status['count']} nodes")
    print(
        f"      avg {status['avg_ping']} ms · fastest {status['fastest_ping']} ms"
        f" · {status['protocols']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
