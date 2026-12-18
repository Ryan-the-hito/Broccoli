#!/usr/bin/env python3
"""PopClip → Broccoli: the selected text goes to Broccoli's door on 127.0.0.1 (the translation popup).
2026-12-18: Broccoli's door is 46152 now; 49152 (the old one) is tried when 46152 does not answer. 49152 is the first
port macOS hands to any program asking for a free one, so another program can hold it: only Broccoli's own "ok"
counts as delivered."""
import json
import os
import sys
import urllib.request

PORTS = (46152, 49152)      # Broccoli's door, then its old one
PATH = "/translate-popup"
ACTION = "translate_popup"


def deliver(text: str) -> bool:
    payload = json.dumps({"action": ACTION, "text": text}).encode("utf-8")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))   # 127.0.0.1 never through a proxy
    for port in PORTS:
        request = urllib.request.Request(
            f"http://127.0.0.1:{port}{PATH}",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with opener.open(request, timeout=2) as response:
                if response.status == 200 and response.read().strip() == b"ok":
                    return True
        except Exception:
            continue
    return False


def main() -> int:
    text = sys.stdin.read()
    if not text:
        text = os.environ.get("POPCLIP_TEXT", "")
    text = text.strip()
    if not text:
        return 1
    return 0 if deliver(text) else 1


if __name__ == "__main__":
    raise SystemExit(main())
