import httpx
import asyncio
import time
import logging
from bs4 import BeautifulSoup
from backend.db import SessionLocal
from backend.crud import create_quote
from backend.config import DATA_DIR, GRAPH_DIR, logger
from backend.models import Quote
from translate import Translator
import pandas as pd
import matplotlib.pyplot as plt

BASE_URL = "https://quotes.toscrape.com"
plt.rcParams["font.family"] = "Meiryo"


async def fetch_page(client: httpx.AsyncClient, page: int):
    try:
        url = f"{BASE_URL}/page/{page}/"
        response = await client.get(url, timeout=10)
        response.raise_for_status()
        logger.info(f"Fetched page {page}")
        return response.text
    except Exception as e:
        logger.error(f"Failed to fetch page {page}: {e}")
        return None

async def scrape_quotes(max_pages: int = 10):
    # Async 並列スクレイピング + 翻訳 + DB保存
    start_time = time.time()
    logger.info("Scraping started")

    translator = Translator(to_lang="ja")
    session = SessionLocal()
    inserted_count = 0

    async with httpx.AsyncClient() as client:
        tasks = [fetch_page(client, i) for i in range(1, max_pages + 1)]
        pages = await asyncio.gather(*tasks)

    for page_number, html in enumerate(pages, start=1):
        if not html:
            continue

        soup = BeautifulSoup(html, "html.parser")
        quotes = soup.find_all("div", class_="quote")
        if not quotes:
            logger.info(f"No quotes found on page {page_number}")
            continue

        for quote in quotes:
            try:
                text_en_tag = quote.find("span", class_="text")
                author_tag = quote.find("small", class_="author")
                tags_tags = quote.find_all("a", class_="tag")

                if not text_en_tag or not author_tag:
                    logger.warning("Missing quote or author")
                    continue

                text_en = text_en_tag.get_text(strip=True)
                author = author_tag.get_text(strip=True)
                tags = ",".join([tag.get_text(strip=True) for tag in tags_tags])

                # 翻訳（失敗したら英語のまま）
                try:
                    text_ja = translator.translate(text_en)
                except Exception as e:
                    logger.warning(f"Translation failed: {e}")
                    text_ja = text_en

                q = create_quote(session, text_en, text_ja, author, tags)
                if q:
                    inserted_count += 1

            except Exception as e:
                logger.error(f"Error parsing quote on page {page_number}: {e}")

    session.close()
    save_data()
    save_graph()

    elapsed = round(time.time() - start_time, 2)
    logger.info(f"Scraping completed | Inserted: {inserted_count} | Time: {elapsed}s")

    return inserted_count

def save_data():
    try:
        session = SessionLocal()
        df = pd.read_sql(session.query(Quote).statement, session.bind)
        session.close()

        if df.empty:
            logger.warning("No data to save")
            return

        df.to_csv(f"{DATA_DIR}/quotes.csv", index=False, encoding="utf-8-sig")
        df.to_json(f"{DATA_DIR}/quotes.json", orient="records", force_ascii=False, indent=2)
        df.to_excel(f"{DATA_DIR}/quotes.xlsx", index=False)
        logger.info("Data exported successfully")

    except Exception as e:
        logger.error(f"Data export failed: {e}")

def save_graph():
    try:
        session = SessionLocal()
        df = pd.read_sql(session.query(Quote).statement, session.bind)
        session.close()

        if df.empty:
            logger.warning("No data to plot")
            return

        counts = df["author"].value_counts()
        plt.figure(figsize=(10, 6))
        counts.plot(kind="bar")
        plt.title("作者別名言数")
        plt.tight_layout()
        plt.savefig(f"{GRAPH_DIR}/author_graph.png")
        plt.close()
        logger.info("Graph generated successfully")

    except Exception as e:
        logger.error(f"Graph generation failed: {e}")