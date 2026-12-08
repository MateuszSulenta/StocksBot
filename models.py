from dataclasses import dataclass, field

@dataclass
class StockData:
    ticker: str
    quote: dict = field(default_factory=dict)
    news: list[dict] = field(default_factory=list)
    recommendations: list[dict] = field(default_factory=list)

