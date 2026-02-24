# main.py
import news_collector
import google_sheets
import logging

if __name__ == "__main__":
    logging.info("="*50)
    logging.info("Запуск основного скрипта")

    # 1. Собираем новости
    print("Сбор новостей...")
    news_df = news_collector.collect_news(max_items_per_feed=5)  # можно изменить количество
    if news_df.empty:
        print("Новостей нет, завершаем работу.")
        logging.info("Новостей нет, завершение.")
    else:
        # 2. Подключаемся к Google Sheets
        print("Подключение к Google Sheets...")
        try:
            sheet = google_sheets.get_sheet()
        except Exception as e:
            print(f"Ошибка подключения к таблице: {e}")
            logging.error(f"Ошибка подключения: {e}")
            exit(1)

        # 3. Добавляем новые записи
        print("Добавление новых записей...")
        added = google_sheets.append_new_news(news_df, sheet)
        print(f"Добавлено {added} новых новостей.")

        # 4. (Опционально) Сохраняем в CSV для бэкапа
        news_collector.save_to_csv(news_df)
        print("CSV сохранён.")

    logging.info("Скрипт завершён.")
