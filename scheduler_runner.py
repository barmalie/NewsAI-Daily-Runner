# scheduler_runner.py
import schedule
import time
import subprocess
import os

def run_main_script():
    """Функция, которая запускает ваш основной скрипт"""
    print("Запуск main.py по расписанию...")
    try:
        # Запускаем main.py как отдельный процесс
        subprocess.run(["python", "main.py"], check=True)
        print("Скрипт выполнен успешно.")
    except Exception as e:
        print(f"Ошибка при выполнении скрипта: {e}")

# Настраиваем расписание: каждый день в 10:00
schedule.every().day.at("10:00").do(run_main_script)

print("Планировщик запущен. Ожидание времени 10:00...")

# Бесконечный цикл, который проверяет, не пора ли выполнить задачу
while True:
    schedule.run_pending()
    time.sleep(60)  # Проверяем каждую минуту
