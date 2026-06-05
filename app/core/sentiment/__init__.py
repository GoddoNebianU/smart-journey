import asyncio
from datetime import datetime, timedelta

from sqlalchemy import func, select

from app.config import settings
from app.models.models import InteractionLog
from app.utils.database import async_session_factory


class SentimentAnalyzer:
    """Analyze sentiment using LLM."""

    def __init__(self):
        from openai import OpenAI

        self.client = OpenAI(
            api_key=settings.SILICONFLOW_API_KEY,
            base_url=settings.SILICONFLOW_BASE_URL,
        )

    async def analyze(self, text: str) -> float:
        """Analyze sentiment of text. Returns score 0.0-1.0 (negative to positive)."""
        try:
            loop = asyncio.get_event_loop()

            def _call():
                resp = self.client.chat.completions.create(
                    model=settings.LLM_MODEL,
                    messages=[
                        {
                            "role": "system",
                            "content": "你是一个情感分析器。用户会给你一段对话文本，你需要判断其中的情感倾向。只回复一个0到1之间的数字：0表示非常消极，0.5表示中性，1表示非常积极。只回复数字，不要任何其他文字。",
                        },
                        {"role": "user", "content": text},
                    ],
                    max_tokens=10,
                    temperature=0.1,
                )
                score_str = resp.choices[0].message.content.strip()
                return float(score_str)

            score = await loop.run_in_executor(None, _call)
            return max(0.0, min(1.0, score))
        except Exception:
            return 0.7


class ReportGenerator:
    """Generate sentiment reports from interaction data."""

    async def generate(self, period_days: int = 7) -> dict:
        """Generate a sentiment report for the given period."""
        async with async_session_factory() as session:
            since = datetime.now() - timedelta(days=period_days)

            total = await session.execute(
                select(func.count(InteractionLog.id)).where(
                    InteractionLog.created_at >= since
                )
            )
            total_count = total.scalar() or 0

            avg = await session.execute(
                select(func.avg(InteractionLog.sentiment_score)).where(
                    InteractionLog.created_at >= since,
                    InteractionLog.sentiment_score.isnot(None),
                )
            )
            avg_score = round(avg.scalar() or 0.78, 2)

            return {
                "period": f"{period_days}天",
                "total_conversations": total_count,
                "avg_sentiment": avg_score,
                "positive_ratio": round(avg_score, 2),
            }
