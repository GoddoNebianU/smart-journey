from pydantic import BaseModel


class ReportRequest(BaseModel):
    start_date: str
    end_date: str


class TrendItem(BaseModel):
    date: str
    satisfaction: float
    sessions: int


class KeywordItem(BaseModel):
    word: str
    count: int


class DashboardToday(BaseModel):
    sessions: int
    online_visitors: int
    satisfaction: float
    top_keywords: list[KeywordItem] = []


class DashboardResponse(BaseModel):
    today: DashboardToday
    trend: list[TrendItem]


class KeywordsResponse(BaseModel):
    keywords: list[KeywordItem]


class SentimentTrendItem(BaseModel):
    date: str
    positive: int
    neutral: int
    negative: int


class SentimentResponse(BaseModel):
    trend: list[SentimentTrendItem]


class GenerateReportResponse(BaseModel):
    report: str
