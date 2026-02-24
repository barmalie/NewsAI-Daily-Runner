# google_sheets.py
import os
import json
import logging
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from dotenv import load_dotenv

# Загружаем переменные окружения из файла .env
load_dotenv()

# Настройка логирования
logging.basicConfig(
    filename='collector.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)

# Конфигурация из переменных окружения
SCOPE = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
SHEET_ID = os.getenv('SHEET_ID')
SHEET_NAME = os.getenv('SHEET_NAME', 'Лист1')  # значение по умолчанию, если не задано
CREDS_JSON = os.getenv('GOOGLE_CREDS_JSON')

# Проверяем, что необходимые переменные заданы
if not SHEET_ID:
    raise ValueError("Переменная окружения SHEET_ID не задана!")
if not CREDS_JSON:
    raise ValueError("Переменная окружения GOOGLE_CREDS_JSON не задана!")

def get_sheet():
    """Подключается к Google Sheets и возвращает объект листа"""
    try:
        # Преобразуем JSON-строку в словарь
        creds_dict = json.loads(CREDS_JSON)
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, SCOPE)
        client = gspread.authorize(creds)
        sheet = client.open_by_key(SHEET_ID).worksheet(SHEET_NAME)
        logging.info("Успешное подключение к Google Sheets")
        return sheet
    except json.JSONDecodeError as e:
        logging.error(f"Ошибка парсинга GOOGLE_CREDS_JSON: {e}")
        raise
    except Exception as e:
        logging.error(f"Ошибка подключения к Google Sheets: {e}")
        raise

# Функции get_existing_links и append_new_news остаются без изменений
def get_existing_links(sheet):
    """Возвращает множество ссылок, которые уже есть в таблице (чтобы избежать дубликатов)"""
    try:
        records = sheet.get_all_values()
        if len(records) <= 1:
            return set()
        links = {row[1] for row in records[1:] if len(row) > 1 and row[1]}
        logging.info(f"Загружено {len(links)} существующих ссылок из таблицы")
        return links
    except Exception as e:
        logging.error(f"Ошибка при получении существующих ссылок: {e}")
        return set()

def append_new_news(df, sheet):
    """
    Добавляет в таблицу только те новости из DataFrame, которых ещё нет (по ссылке).
    Возвращает количество добавленных записей.
    """
    if df.empty:
        return 0

    existing_links = get_existing_links(sheet)
    added = 0

    for _, row in df.iterrows():
        link = row.get('link', '')
        if link in existing_links:
            logging.debug(f"Новость уже есть: {link}")
            continue

        new_row = [
            row.get('published', ''),
            row.get('title', ''),
            link,
            row.get('summary', ''),
            row.get('source', ''),
            'new'
        ]
        try:
            sheet.append_row(new_row, value_input_option='USER_ENTERED')
            added += 1
            logging.info(f"Добавлена новость: {row.get('title')}")
        except Exception as e:
            logging.error(f"Ошибка при добавлении строки {link}: {e}")

    logging.info(f"Всего добавлено {added} новых записей")
    return added
