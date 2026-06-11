import sqlite3
import pandas as pd
import os
from pathlib import Path

# Шляхи до файлів
BASE_DIR = Path(__file__).parent.parent
DB_PATH = BASE_DIR / "finance.db"
CSV_PATH = BASE_DIR / "data" / "transactions.csv"


def init_db():
    if DB_PATH.exists():
        print(f"База {DB_PATH.name} вже існує. Видаляємо для чистого запуску...")
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)

    try:
        df = pd.read_csv(CSV_PATH)
    except FileNotFoundError:
        print(f"Помилка: Файл {CSV_PATH} не знайдено. Спочатку запусти generate.py!")
        return

    # Завантажуємо pandas dataframe прямо в SQLite
    df.to_sql("transactions", conn, if_exists="replace", index=False)
    print(f"Успішно завантажено {len(df)} транзакцій у базу {DB_PATH.name}.")

    # Створюємо індекси для швидшого пошуку
    conn.execute("CREATE INDEX idx_date ON transactions(date)")
    conn.execute("CREATE INDEX idx_category ON transactions(category)")
    conn.close()


def execute_query(query: str, params: tuple = ()) -> list[dict]:
    """Виконує SQL запит і повертає результати у вигляді списку словників."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return [dict(row) for row in rows]


if __name__ == "__main__":
    init_db()