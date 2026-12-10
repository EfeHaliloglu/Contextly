from pathlib import Path

from httpx import ASGITransport, AsyncClient

from app.core.config import get_settings
from app.main import create_app


async def test_spa_shell_served_for_routes_and_files(tmp_path: Path) -> None:
    (tmp_path / "200.html").write_text("<html>shell</html>", encoding="utf-8")
    (tmp_path / "robots.txt").write_text("User-agent: *", encoding="utf-8")
    (tmp_path.parent / "secret.txt").write_text("nope", encoding="utf-8")
    app = create_app(get_settings().model_copy(update={"frontend_dist": tmp_path}))

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://t") as c:
        assert "shell" in (await c.get("/")).text
        assert "shell" in (await c.get("/lexicon/deep/route")).text
        assert (await c.get("/robots.txt")).text == "User-agent: *"
        assert "nope" not in (await c.get("/../secret.txt")).text
        assert (await c.get("/api/v1/unknown")).status_code == 404


async def test_prerendered_pages_caching_and_csp(tmp_path: Path) -> None:
    (tmp_path / "200.html").write_text("<script>shell()</script>shell", encoding="utf-8")
    (tmp_path / "index.html").write_text("<script>landing()</script>landing", encoding="utf-8")
    immutable = tmp_path / "_app" / "immutable"
    immutable.mkdir(parents=True)
    (immutable / "app.abc123.js").write_text("console.log(1);" * 200, encoding="utf-8")
    app = create_app(get_settings().model_copy(update={"frontend_dist": tmp_path}))

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://t") as c:
        landing = await c.get("/")
        assert landing.text.endswith("landing")  # the prerendered page, not the shell
        assert landing.headers["cache-control"] == "no-cache"
        assert "shell" in (await c.get("/hub")).text

        csp = landing.headers["content-security-policy"]
        assert csp.count("'sha256-") == 2  # both pages' inline scripts are allowed

        script = await c.get("/_app/immutable/app.abc123.js", headers={"accept-encoding": "gzip"})
        assert script.headers["cache-control"] == "public, max-age=31536000, immutable"
        assert script.headers["content-encoding"] == "gzip"

        api = await c.get("/api/v1/unknown", headers={"accept-encoding": "gzip"})
        assert "content-encoding" not in api.headers  # never compress API bodies
