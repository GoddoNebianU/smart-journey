"""覆盖 app/tasks/startup.py 的启动初始化逻辑。

startup() 调用 init_db()、rag_service.build_index() 与 scheduler 接线（add_job + start）；
build_index/scheduler 失败时应优雅降级（不抛出）。init_db 失败则向上传播。
"""
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.tasks import startup as startup_module


class TestStartup:
    @pytest.mark.asyncio
    async def test_startup_success(self):
        """init_db、build_index、scheduler 均成功 → 三者各调用一次。"""
        mock_scheduler = MagicMock()
        mock_scheduler.running = False
        mock_scheduler.start = MagicMock()

        with patch("app.tasks.startup.init_db", new_callable=AsyncMock) as mock_init_db, \
             patch("app.services.rag_service.build_index", new_callable=AsyncMock) as mock_build, \
             patch("app.tasks.startup.scheduler", mock_scheduler):
            await startup_module.startup()

            mock_init_db.assert_awaited_once()
            mock_build.assert_awaited_once()
            assert mock_scheduler.add_job.call_count == 2
            mock_scheduler.start.assert_called_once()
            job_ids = [c.kwargs.get("id") for c in mock_scheduler.add_job.call_args_list]
            assert "daily_aggregation" in job_ids
            assert "media_cleanup" in job_ids
            daily_call = next(c for c in mock_scheduler.add_job.call_args_list if c.kwargs.get("id") == "daily_aggregation")
            assert daily_call.kwargs.get("hour") == 0
            assert daily_call.kwargs.get("minute") == 5
            assert daily_call.kwargs.get("replace_existing") is True

    @pytest.mark.asyncio
    async def test_startup_skips_start_when_already_running(self):
        """scheduler.running=True 时跳过 start（幂等，防重复启动）。"""
        mock_scheduler = MagicMock()
        mock_scheduler.running = True
        mock_scheduler.start = MagicMock()

        with patch("app.tasks.startup.init_db", new_callable=AsyncMock), \
             patch("app.services.rag_service.build_index", new_callable=AsyncMock), \
             patch("app.tasks.startup.scheduler", mock_scheduler):
            await startup_module.startup()

            assert mock_scheduler.add_job.call_count == 2
            mock_scheduler.start.assert_not_called()

    @pytest.mark.asyncio
    async def test_startup_index_failure_graceful(self):
        """build_index 抛异常时，startup 仍接线 scheduler（优雅降级）。"""
        mock_scheduler = MagicMock()
        mock_scheduler.running = False
        mock_scheduler.start = MagicMock()

        with patch("app.tasks.startup.init_db", new_callable=AsyncMock), \
             patch(
                 "app.services.rag_service.build_index",
                 side_effect=RuntimeError("index build failed"),
             ), \
             patch("app.tasks.startup.scheduler", mock_scheduler):
            # 不应抛出
            await startup_module.startup()
            # scheduler 仍应被接线
            assert mock_scheduler.add_job.call_count == 2
            mock_scheduler.start.assert_called_once()

    @pytest.mark.asyncio
    async def test_startup_db_failure_propagates(self):
        """init_db 抛异常时，build_index 与 scheduler 均不应被调用。"""
        mock_scheduler = MagicMock()
        mock_scheduler.running = False
        mock_scheduler.start = MagicMock()

        with patch(
            "app.tasks.startup.init_db",
            side_effect=RuntimeError("db init failed"),
        ), \
             patch("app.services.rag_service.build_index", new_callable=AsyncMock) as mock_build, \
             patch("app.tasks.startup.scheduler", mock_scheduler):
            with pytest.raises(RuntimeError, match="db init failed"):
                await startup_module.startup()
            mock_build.assert_not_called()
            mock_scheduler.add_job.assert_not_called()
            mock_scheduler.start.assert_not_called()


class TestShutdown:
    def test_shutdown_no_error(self):
        """scheduler.running=True 时 shutdown 调用 scheduler.shutdown。"""
        mock_scheduler = MagicMock()
        mock_scheduler.running = True

        with patch("app.tasks.startup.scheduler", mock_scheduler):
            startup_module.shutdown()

        mock_scheduler.shutdown.assert_called_once_with(wait=False)

    def test_shutdown_skips_when_not_running(self):
        """scheduler 未运行时不调用 shutdown（防 SchedulerNotRunningError）。"""
        mock_scheduler = MagicMock()
        mock_scheduler.running = False

        with patch("app.tasks.startup.scheduler", mock_scheduler):
            startup_module.shutdown()

        mock_scheduler.shutdown.assert_not_called()


class TestStartupIdempotent:
    @pytest.mark.asyncio
    async def test_multiple_calls(self):
        """多次调用 startup 都应完整执行（add_job 用 replace_existing 保证幂等）。"""
        mock_scheduler = MagicMock()
        mock_scheduler.running = False
        mock_scheduler.start = MagicMock()

        with patch("app.tasks.startup.init_db", new_callable=AsyncMock) as mock_init_db, \
             patch("app.services.rag_service.build_index", new_callable=AsyncMock) as mock_build, \
             patch("app.tasks.startup.scheduler", mock_scheduler):
            await startup_module.startup()
            await startup_module.startup()

            assert mock_init_db.await_count == 2
            assert mock_build.await_count == 2
            assert mock_scheduler.add_job.call_count == 4
            # replace_existing=True 保证多次 add_job 同一 id 不报错

