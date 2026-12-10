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
