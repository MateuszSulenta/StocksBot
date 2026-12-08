class NewsSummarizer:
    PROMPT_TEMPLATE = """Jesteś asystentem streszczającym informacje giełdowe.
    Na podstawie WYŁĄCZNIE poniższych danych o spółce {ticker} przygotuj raport
    w dokładnie takiej strukturze (zachowaj nagłówki z emotikonami):

    📝 Podsumowanie
    (max 3 zdania)

    📌 Najważniejsze punkty
    (3 punkty, każdy od myślnika)

    ⚠️ Ryzyka
    (ryzyka wspomniane w newsach; jeśli ich nie ma, napisz: brak w newsach)

    💵 Notowania
    (cena, zmiana dzienna, max, min, poprzednie zamknięcie)

    🎯 Rekomendacje analityków
    (obecny i poprzedni miesiąc oraz trend między nimi)

    🧭 Co dalej
    (krótki wniosek na podstawie trendu i newsów, co warto obserwować)

    Zasady: nie używaj Markdown (żadnych gwiazdek ani #), pisz zwykłym tekstem.
    Nie dodawaj informacji spoza podanych danych. Odpowiadaj po polsku.

    Notowania:
    {quote_text}

    Rekomendacje analityków:
    {recommendations}

    Newsy:
    {news_text}
    """
    def __init__(self, model):
        self.model = model

    @staticmethod
    def format_quote(quote):
        if not quote:
            return "Brak wartości notowań"
        return (
            f"cena: {quote.get('c')}, zmiana dzienna: {quote.get('dp')}%, "
            f"max: {quote.get('h')}, min: {quote.get('l')}, "
            f"poprzednie zamknięcie: {quote.get('pc')}"
        )

    @staticmethod
    def format_news(news: list[dict]) -> str:
        return "\n".join(
            f"- [{n.get('source', '?')}] {n.get('headline', '')}: {n.get('summary', '')}"
            for n in news
        )

    @staticmethod
    def format_recommendations(history: list[dict]) -> str:
        if not history:
            return "brak danych o rekomendacjach"
        lines = []
        for rec in history[:2]:  # najnowszy i poprzedni miesiąc
            lines.append(
                f"- {rec.get('period')}: strong buy {rec.get('strongBuy')}, "
                f"buy {rec.get('buy')}, hold {rec.get('hold')}, "
                f"sell {rec.get('sell')}, strong sell {rec.get('strongSell')}"
            )
        return "\n".join(lines)

    def build_prompt(self, ticker: str, quote: dict, news: list[dict], recommendations: dict) -> str:
        return self.PROMPT_TEMPLATE.format(
            ticker = ticker,
            quote_text = self.format_quote(quote),
            news_text = self.format_news(news),
            recommendations = self.format_recommendations(recommendations)
        )

    def summarize(self, ticker: str, quote: dict, news: list[dict], recommendations: list[dict]) -> str | None:
        if not news:
            return None
        response = self.model.invoke(self.build_prompt(ticker, quote, news, recommendations))
        return self._extract_text(response.content)

    @staticmethod
    def _extract_text(content) -> str:
        if isinstance(content, str):
            return content

        extracted_text = []

        for block in content:
            if isinstance(block, dict):
                text = block.get("text", "")
                extracted_text.append(text)
        return "".join(extracted_text)




