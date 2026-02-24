# main.py
from datetime import datetime

# Получаем текущее время
now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Создаем или открываем файл лога и пишем в него строку о запуске
with open("trigger_log.txt", "a", encoding="utf-8") as f:
    f.write(f"Скрипт запущен в {now}\n")

print(f"Лог записан: trigger_log.txt")
