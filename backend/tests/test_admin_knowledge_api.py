import io
from unittest.mock import patch

import httpx
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base, get_db
from app.models import KnowledgeDoc, ScenicArea

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
k_api_engine = create_async_engine(TEST_DB_URL, echo=False)
KApiSession = async_sessionmaker(k_api_engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with KApiSession() as session:
        yield session


from fastapi import FastAPI

from app.api.admin_knowledge import router as knowledge_router

app = FastAPI()
app.include_router(knowledge_router)
app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture(autouse=True)
async def setup_api_db():
    async with k_api_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with k_api_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def seeded_knowledge():
    async with KApiSession() as db:
        area = ScenicArea(id="lingshan", name="灵山胜境")
        db.add(area)
        await db.flush()

        doc = KnowledgeDoc(
            id="doc-1",
            scenic_area_id="lingshan",
            filename="doc-1.txt",
            file_type="txt",
            file_path="/fake/path/doc-1.txt",
            file_size=100,
            chunk_count=0,
            status="pending",
        )
        db.add(doc)
        await db.commit()


class TestAdminKnowledgeAuth:
    @pytest.mark.asyncio
    async def test_list_without_auth(self, seeded_knowledge):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/admin/knowledge", params={"scenic_area_id": "lingshan"})
            assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_upload_without_auth(self, seeded_knowledge):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            files = {"file": ("test.txt", io.BytesIO(b"content"), "text/plain")}
            resp = await client.post(
                "/api/admin/knowledge",
                files=files,
                params={"scenic_area_id": "lingshan"},
            )
            assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_delete_without_auth(self, seeded_knowledge):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.delete(
                "/api/admin/knowledge/doc-1",
                params={"scenic_area_id": "lingshan"},
            )
            assert resp.status_code == 401


class TestAdminKnowledgeList:
    @pytest.mark.asyncio
    async def test_list_knowledge(self, seeded_knowledge):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.get(
                    "/api/admin/knowledge",
                    params={"scenic_area_id": "lingshan"},
                    headers={"Authorization": "Bearer test-key"},
                )
                assert resp.status_code == 200
                data = resp.json()
                assert "docs" in data
                assert len(data["docs"]) >= 1
                item = data["docs"][0]
                assert item["id"] == "doc-1"
                assert "filename" in item
                assert "file_type" in item
                assert "chunk_count" in item
                assert "status" in item
                assert "uploaded_at" in item


class TestAdminKnowledgeUpload:
    @pytest.mark.asyncio
    async def test_upload_txt_file(self, seeded_knowledge, tmp_path):
        with patch("app.api.admin_auth.settings") as auth_mock, patch(
            "app.api.admin_knowledge.settings"
        ) as knowledge_mock:
            auth_mock.admin_api_key = "test-key"
            knowledge_mock.data_dir = str(tmp_path)
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                content = b"Hello, this is a test document."
                files = {"file": ("test.txt", io.BytesIO(content), "text/plain")}
                resp = await client.post(
                    "/api/admin/knowledge",
                    files=files,
                    params={"scenic_area_id": "lingshan"},
                    headers={"Authorization": "Bearer test-key"},
                )
                assert resp.status_code == 200
                data = resp.json()
                assert data["filename"] == "test.txt"
                assert data["file_type"] == "txt"
                assert data["status"] == "pending"
                assert "id" in data

    @pytest.mark.asyncio
    async def test_upload_no_filename(self, seeded_knowledge, tmp_path):
        with patch("app.api.admin_auth.settings") as auth_mock, patch(
            "app.api.admin_knowledge.settings"
        ) as knowledge_mock:
            auth_mock.admin_api_key = "test-key"
            knowledge_mock.data_dir = str(tmp_path)
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                # httpx files= param converts empty filename to form field (not file upload),
                # so we send raw multipart to preserve filename="" and trigger the 400 handler.
                boundary = "----TestBoundary"
                body = (
                    f"------TestBoundary\r\n"
                    f'Content-Disposition: form-data; name="file"; filename=""\r\n'
                    f"Content-Type: application/octet-stream\r\n\r\n"
                    f"content\r\n"
                    f"------TestBoundary--\r\n"
                ).encode()
                resp = await client.post(
                    "/api/admin/knowledge",
                    content=body,
                    params={"scenic_area_id": "lingshan"},
                    headers={
                        "Authorization": "Bearer test-key",
                        "Content-Type": f"multipart/form-data; boundary=----TestBoundary",
                    },
                )
                assert resp.status_code == 400

    @pytest.mark.asyncio
    async def test_upload_invalid_file_type(self, seeded_knowledge, tmp_path):
        with patch("app.api.admin_auth.settings") as auth_mock, patch(
            "app.api.admin_knowledge.settings"
        ) as knowledge_mock:
            auth_mock.admin_api_key = "test-key"
            knowledge_mock.data_dir = str(tmp_path)
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                files = {"file": ("malware.exe", io.BytesIO(b"evil"), "application/octet-stream")}
                resp = await client.post(
                    "/api/admin/knowledge",
                    files=files,
                    params={"scenic_area_id": "lingshan"},
                    headers={"Authorization": "Bearer test-key"},
                )
                assert resp.status_code == 400


class TestAdminKnowledgeDelete:
    @pytest.mark.asyncio
    async def test_delete_existing_doc(self, seeded_knowledge):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.delete(
                    "/api/admin/knowledge/doc-1",
                    params={"scenic_area_id": "lingshan"},
                    headers={"Authorization": "Bearer test-key"},
                )
                assert resp.status_code == 200
                data = resp.json()
                assert data["status"] == "ok"

    @pytest.mark.asyncio
    async def test_delete_nonexistent_doc(self, seeded_knowledge):
        with patch("app.api.admin_auth.settings") as mock:
            mock.admin_api_key = "test-key"
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                resp = await client.delete(
                    "/api/admin/knowledge/nonexistent",
                    params={"scenic_area_id": "lingshan"},
                    headers={"Authorization": "Bearer test-key"},
                )
                assert resp.status_code == 404
