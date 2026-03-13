"""
Integration tests for the SpendSense API.
Uses an in-memory SQLite database — no external services required.
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from backend.main import app
from backend.models.database import Base, get_db

# Use in-memory SQLite for tests
TEST_DB_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSession = async_sessionmaker(bind=test_engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with TestSession() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


@pytest_asyncio.fixture
async def auth_client(client):
    """Register and log in a test user, return authenticated client."""
    await client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "testpassword123",
        "full_name": "Test User",
    })
    resp = await client.post("/auth/login", data={
        "username": "test@example.com",
        "password": "testpassword123",
    })
    token = resp.json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_register_and_login(client):
    resp = await client.post("/auth/register", json={
        "email": "new@example.com",
        "password": "secure123",
    })
    assert resp.status_code == 201
    assert resp.json()["email"] == "new@example.com"

    resp = await client.post("/auth/login", data={
        "username": "new@example.com",
        "password": "secure123",
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()


@pytest.mark.asyncio
async def test_duplicate_register(client):
    await client.post("/auth/register", json={"email": "dup@x.com", "password": "pass"})
    resp = await client.post("/auth/register", json={"email": "dup@x.com", "password": "pass"})
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_upload_csv(auth_client):
    csv_data = b"Date,Description,Amount\n2026-01-15,Starbucks,-5.75\n2026-01-16,Payroll,2500.00\n"
    resp = await auth_client.post(
        "/transactions/upload",
        files={"file": ("test.csv", csv_data, "text/csv")},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["imported"] == 2


@pytest.mark.asyncio
async def test_list_transactions(auth_client):
    csv_data = b"Date,Description,Amount\n2026-01-15,Amazon,-89.99\n"
    await auth_client.post(
        "/transactions/upload",
        files={"file": ("test.csv", csv_data, "text/csv")},
    )
    resp = await auth_client.get("/transactions/")
    assert resp.status_code == 200
    assert len(resp.json()) == 1


@pytest.mark.asyncio
async def test_summary_empty(auth_client):
    resp = await auth_client.get("/transactions/summary")
    assert resp.status_code == 200
    assert resp.json()["total_transactions"] == 0


@pytest.mark.asyncio
async def test_chat_mock(auth_client):
    resp = await auth_client.post("/chat/", json={"message": "How much did I spend?"})
    assert resp.status_code == 200
    assert "reply" in resp.json()


@pytest.mark.asyncio
async def test_budget_crud(auth_client):
    # Create
    resp = await auth_client.post("/budgets/", json={
        "category": "Dining", "monthly_limit": 300.0, "month": 1, "year": 2026
    })
    assert resp.status_code == 201
    bid = resp.json()["id"]

    # List
    resp = await auth_client.get("/budgets/")
    assert len(resp.json()) == 1

    # Delete
    resp = await auth_client.delete(f"/budgets/{bid}")
    assert resp.status_code == 204
