from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.interaction_repo import InteractionRepository


class DashboardService:
    def __init__(self, session: AsyncSession):
        self._session = session
        self._repo = InteractionRepository()

    async def get_stats(self) -> dict:
        try:
            today_interactions = await self._repo.count_today_interactions(self._session)
            today_visitors = await self._repo.count_today_unique_sessions(self._session)
            avg_satisfaction = await self._repo.get_avg_satisfaction(self._session)
            avg_response_time = await self._repo.get_avg_response_time(self._session)
            return {
                "today_visitors": today_visitors,
                "online_count": 0,
                "avg_satisfaction": round(avg_satisfaction, 2),
                "avg_response_time": round(avg_response_time, 0),
                "today_interactions": today_interactions,
            }
        except Exception:
            return {
                "today_visitors": 0,
                "online_count": 0,
                "avg_satisfaction": 0.0,
                "avg_response_time": 0.0,
                "today_interactions": 0,
            }

    async def get_hot_questions(self, limit: int = 10) -> list[dict]:
        try:
            return await self._repo.get_hot_questions(self._session, limit=limit)
        except Exception:
            return []

    async def get_sentiment_trend(self, days: int = 7) -> list[dict]:
        try:
            return await self._repo.get_sentiment_trend(self._session, days=days)
        except Exception:
            return []
