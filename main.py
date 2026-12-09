import time
from asyncio import print_call_graph
from datetime import date, timedelta
from dotenv import load_dotenv
from finnhub_client import FinnhubClient
from gemini_model import GeminiModel
from news_summarizer import NewsSummarizer
from telegram_notifier import TelegramNotifier
from config import TICKERS

load_dotenv()

def process_ticker(ticker, finnhub, summarizer, notifier):
    today = date.today()
    date_from = (today - timedelta(days=1)).isoformat()
    date_to = today.isoformat()

    quote = finnhub.get_quote(ticker)
    recommendations = finnhub.get_recommendations(ticker)
    news = finnhub.get_company_news(ticker, date_from, date_to)
    summary = summarizer.summarize(ticker, quote, news, recommendations)

    if summary:
        notifier.send_message(f"{ticker}\n\n{summary}", parse_mode=None)


def main():
    finnhub = FinnhubClient()
    summarizer = NewsSummarizer(GeminiModel())
    notifier = TelegramNotifier()

    for ticker in TICKERS:
        try:
            process_ticker(ticker, finnhub, summarizer, notifier)
        except Exception as e:
            print(f"{ticker}: błąd - {e}")
        time.sleep(2)

if __name__ == "__main__":
    main()

