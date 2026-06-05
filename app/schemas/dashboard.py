from pydantic import BaseModel


class DailyStats(BaseModel):
    total_interactions: int = 0
    unique_visitors: int = 0
    avg_response_ms: float = 0
    avg_satisfaction: float = 0


class DashboardStatsOut(BaseModel):
    today: DailyStats
    hot_questions: list[dict]
    satisfaction_distribution: dict
    online_users: int = 0


class DailySentiment(BaseModel):
    date: str
    avg_score: float
    count: int


class DashboardTrendsOut(BaseModel):
    period: str
    daily_stats: list[DailySentiment]
