"""覆盖 app/tasks/startup.py 的启动初始化逻辑。

startup() 调用 init_db() 与 rag_service.build_index()；
build_index 失败时应优雅降级（不抛出）。
"""
from unittest.mock import AsyncMock, patch

import pytest

from app.tasks import startup as startup_module


class TestStartup:
    @pytest.mark.asyncio
    async def test_startup_success(self):
        """init_db 与 build_index 均成功 → 正常完成，两者各调用一次。"""
        with patch("app.tasks.startup.init_db", new_callable=AsyncMock) as mock_init_db, \
             patch("app.services.rag_service.build_index", new_callable=AsyncMock) as mock_build:
            await startup_module.startup()

            mock_init_db.assert_awaited_once()
            mock_build.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_startup_index_failure_graceful(self):
        """build_index 抛异常时，startup 不崩溃（优雅降级）。"""
        with patch("app.tasks.startup.init_db", new_callable=AsyncMock), \
             patch(
                 "app.services.rag_service.build_index",
                 side_effect=RuntimeError("index build failed"),
             ):
            # 不应抛出
            await startup_module.startup()

    @pytest.mark.asyncio
    async def test_startup_db_failure_propagates(self):
        """init_db 抛异常时（非索引错误），异常向上传播。"""
        with patch(
            "app.tasks.startup.init_db",
            side_effect=RuntimeError("db init failed"),
        ), \
             patch("app.services.rag_service.build_index", new_callable=AsyncMock) as mock_build:
            with pytest.raises(RuntimeError, match="db init failed"):
                await startup_module.startup()
            # init_db 失败时 build_index 不应被调用
            mock_build.assert_not_called()


class TestShutdown:
    def test_shutdown_no_error(self):
        """shutdown 仅记日志，不应抛出。"""
        startup_module.shutdown()


class TestStartupIdempotent:
    @pytest.mark.asyncio
    async def test_multiple_calls(self):
        """多次调用 startup 都应完整执行（不缓存、不短路）。"""
        with patch("app.tasks.startup.init_db", new_callable=AsyncMock) as mock_init_db, \
             patch("app.services.rag_service.build_index", new_callable=AsyncMock) as mock_build:
            await startup_module.startup()
            await startup_module.startup()

            assert mock_init_db.await_count == 2
            assert mock_build.await_count == 2
