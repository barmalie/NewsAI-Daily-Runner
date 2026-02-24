# news_collector.py
import feedparser
import pandas as pd
from datetime import datetime
import logging
import os
import re
import html

def sanitize_text(text, max_length=500):
    """Очистка текста от управляющих символов, декодинг HTML, обрезка длины."""
    if not isinstance(text, str):
        return ""
    # Удаляем управляющие символы (ASCII 0-31, кроме 9 (tab), 10 (LF), 13 (CR))
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    # Декодируем HTML-сущности
    text = html.unescape(text)
    # Обрезаем длину
    if len(text) > max_length:
        text = text[:max_length] + "..."
    return text.strip()

def sanitize_url(url):
    """Проверяет, что URL начинается с http:// или https://, иначе возвращает пустую строку."""
    if not isinstance(url, str):
        return ""
    url = url.strip()
    if url.startswith(('http://', 'https://')):
        return url
    return ""

# Настройка логирования (будем писать в файл, чтобы видеть, что происходило)
logging.basicConfig(
    filename='collector.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)

# Список RSS-лент (вы можете добавить свои)
RSS_FEEDS = [
    "http://lenta.ru/rss",                  # Lenta.ru
    "http://www.kommersant.ru/RSS/news.xml", # Коммерсантъ
    "http://static.feed.rbc.ru/rbc/logical/footer/news.rss", # РБК
    "https://news.yandex.ru/index.rss",      # Яндекс.Новости (общая лента)
    "http://feeds.bbci.co.uk/russian/rss.xml" # BBC Russian
]

def collect_news(max_items_per_feed=5):
    """
    Собирает новости из RSS-лент.
    Возвращает DataFrame с колонками: title, link, published, summary, source
    """
    all_news = []

    for feed_url in RSS_FEEDS:
        logging.info(f"Обрабатываю RSS: {feed_url}")
        try:
            feed = feedparser.parse(feed_url)
            # Проверяем, удалось ли получить ленту
            if feed.bozo:  # bozo = 1 если были ошибки парсинга
                logging.warning(f"Проблемы при парсинге {feed_url}: {feed.bozo_exception}")
                continue

            # Берём первые max_items_per_feed записей
            for entry in feed.entries[:max_items_per_feed]:
                news_item = {
                    'title': sanitize_text(entry.get('title', ''), max_length=300),
                    'link': sanitize_url(entry.get('link', '')),
                    'published': entry.get('published', ''),  # дата обычно безопасна
                    'summary': sanitize_text(entry.get('summary', ''), max_length=1000),
                    'source': sanitize_text(feed.feed.get('title', feed_url), max_length=100)
                }
                all_news.append(news_item)

        except Exception as e:
            logging.error(f"Ошибка при обработке {feed_url}: {e}")
            continue

    # Создаём DataFrame
    df = pd.DataFrame(all_news)
    # Удаляем дубликаты по заголовку (иногда одни и те же новости попадают в разные ленты)
    if not df.empty:
        df.drop_duplicates(subset=['title'], inplace=True)
        logging.info(f"Всего собрано {len(df)} уникальных новостей")
    else:
        logging.warning("Нет новостей!")

    return df

def save_to_csv(df):
    """Сохраняет DataFrame в CSV с именем, содержащим сегодняшнюю дату"""
    if df.empty:
        logging.info("DataFrame пуст, сохранение не требуется.")
        return

    today_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"news_{today_str}.csv"
    # Сохраняем без индекса, с правильной кодировкой для русского языка
    df.to_csv(filename, index=False, encoding='utf-8-sig')
    logging.info(f"Данные сохранены в {filename}")
    print(f"Сохранено {len(df)} новостей в {filename}")

if __name__ == "__main__":
    print("Запуск сбора новостей...")
    news_df = collect_news()
    save_to_csv(news_df)
    print("Готово!")
