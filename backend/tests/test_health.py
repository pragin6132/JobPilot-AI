"""
Smoke test proving the app boots and DI wiring is intact. Full test suite
(auth flow, repository CRUD, AI provider mocking) should use pytest-asyncio
fixtures with a dedicated test database — see docs/architecture/testing.md.
"""
import pytest
from httpx import ASGITransport, AsyncClient

from main import app


@pytest.mark.asyncio
async def test_health_check():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
