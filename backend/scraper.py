# 非同期スクレイピング（HTTPX + 複数ページ対応）
import httpx
from bs4 import BeautifulSoup
from backend.models import Quote
from backend.db import SessionLocal
from backend.config import DATA_DIR, GRAPH_DIR
from backend.crud import create_quote
from translate import Translator
import pandas as pd
import matplotlib.pyplot as plt
import asyncio
import logging

BASE_URL = "https://quotes.toscrape.com"
plt.rcParams["font.family"] = "Meiryo"  # 文字化け防止

async def fetch_page(client: httpx.AsyncClient, page: int):
    url = f"{BASE_URL}/page/{page}/"
    try:
        res = await client.get(url, timeout=10)
        if res.status_code != 200:
            logging.warning(f"Page {page} returned status {res.status_code}")
            return None
        return res.text
    except Exception as e:
        logging.error(f"HTTPX error on page {page}: {e}")
        print(f"HTTPX error on page {page}:", e)
        return None

async def scrape_quotes():
    translator = Translator(to_lang="ja")
    session = SessionLocal()
    inserted_count = 0

    async with httpx.AsyncClient() as client:
        page = 1
        while True:
            html = await fetch_page(client, page)
            if not html:
                break

            soup = BeautifulSoup(html, "html.parser")
            quotes = soup.find_all("div", class_="quote")
            if not quotes:
                break

            for quote in quotes:
                try:
                    text_en = quote.find("span", class_="text").text
                    author = quote.find("small", class_="author").text
                    tags = ",".join([tag.text for tag in quote.find_all("a", class_="tag")])

                    # 翻訳は例外処理で保護
                    try:
                        text_ja = translator.translate(text_en)
                    except Exception as e:
                        logging.warning(f"Translation failed for quote `{text_en}`: {e}")
                        print("Translation failed:", e)
                        text_ja = text_en

                    q = create_quote(session, text_en, text_ja, author, tags)
                    if q:
                        inserted_count += 1

                except Exception as e:
                    logging.error(f"Quote parse/DB insert failed: {e}")

            page += 1

    session.close()
    
    logging.info(f"Scraping finished. Inserted {inserted_count} quotes.")

    # データ保存
    save_data()
    save_graph()

    return inserted_count

def save_data():
    try:
        session = SessionLocal()
        df = pd.read_sql(session.query(Quote).statement, session.bind)
        session.close()
        df.to_csv(f"{DATA_DIR}/quotes.csv", index=False, encoding="utf-8-sig")
        df.to_json(f"{DATA_DIR}/quotes.json", orient="records", force_ascii=False, indent=2)
        df.to_excel(f"{DATA_DIR}/quotes.xlsx", index=False)
        logging.info("Data exported to CSV/JSON/Excel successfully.")
    except Exception as e:
        logging.error(f"Data export failed: {e}")

def save_graph():
    try:
        session = SessionLocal()
        df = pd.read_sql(session.query(Quote).statement, session.bind)
        session.close()
        counts = df["author"].value_counts()
        plt.figure(figsize=(10,6))
        counts.plot(kind="bar")
        plt.title("作者別名言数")
        plt.tight_layout()
        plt.savefig(f"{GRAPH_DIR}/author_graph.png")
        plt.close()
        logging.info("Graph saved successfully.")
    except Exception as e:
        logging.error(f"Graph generation failed: {e}")