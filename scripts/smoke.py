"""Smoke test for a running Contextly: health, the app page, sign-up and one finished test.

    python scripts/smoke.py http://localhost:8000
    python scripts/smoke.py https://contextly.example.com

Standard library only, so it runs anywhere. It signs up a throwaway learner
(smoke-<time>@example.com); delete it later from that account's Profile page if you like.
Exits with 1 on the first failed step.
"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from http.cookiejar import CookieJar
from typing import Any

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
jar = CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def call(method: str, path: str, body: Any = None) -> Any:
    csrf = next((c.value for c in jar if c.name == "ctx_csrf"), "")
    headers = {"accept": "application/json", "origin": BASE, "x-csrf-token": csrf or ""}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["content-type"] = "application/json"
    request = urllib.request.Request(
        f"{BASE}/api/v1{path}", data, headers, method=method
    )
    with opener.open(request, timeout=30) as response:
        raw = response.read()
    return json.loads(raw) if raw else None


def step(name: str, check: Any) -> None:
    if not check:
        raise SystemExit(f"FAIL  {name}")
    print(f"ok    {name}")


def main() -> None:
    health = call("GET", "/health")
    step("health: API and database", health == {"status": "ok", "database": "ok"})

    with opener.open(f"{BASE}/", timeout=30) as response:
        page = response.read().decode()
        csp = response.headers.get("content-security-policy", "")
    step("the app page is served", "<html" in page and "_app/" in page)
    step("the page has a CSP", "default-src" in csp)

    email = f"smoke-{int(time.time())}@example.com"
    call(
        "POST",
        "/auth/register",
        {
            "display_name": "Smoke",
            "email": email,
            "password": "Quiet test run, number 7",
        },
    )
    step("sign up", any(c.name == "ctx_access" for c in jar))

    tests = call("GET", "/tests")
    step("the test list has tests", len(tests) >= 1)

    attempt = call("POST", f"/tests/{tests[0]['slug']}/attempts")
    for question in attempt["questions"]:
        call(
            "POST",
            f"/attempts/{attempt['id']}/answers",
            {"question_id": question["id"], "option_id": question["options"][0]["id"]},
        )
    summary = call("POST", f"/attempts/{attempt['id']}/finish")
    step(f"finish a test ({len(attempt['questions'])} questions)", summary is not None)
    print("smoke test passed")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as error:
        raise SystemExit(
            f"FAIL  {error.code} {error.url}: {error.read().decode()[:300]}"
        ) from None
