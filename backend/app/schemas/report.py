from pydantic import BaseModel


class ReportRequest(BaseModel):
    start_date: str
    end_date: str


class TrendItem(BaseModel):
    date: str
    satisfaction: float
    sessions: int


class DashboardResponse(BaseModel):
    today: dict
    trend: list[TrendItem]


class KeywordItem(BaseModel):
    word: str
    count: int


class SentimentTrendItem(BaseModel):
    date: str
    positive: int
    neutral: int
    negative: int


class SentimentResponse(BaseModel):
    trend: list[SentimentTrendItem]


class GenerateReportResponse(BaseModel):
    report: str
