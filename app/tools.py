from langchain_core.tools import tool
from app.database import execute_query
import json

@tool
def execute_sql(query: str) -> str:
    """
    Виконує довільний SQL запит до таблиці transactions.
    Поля таблиці: date (TEXT), merchant (TEXT), amount (REAL), currency (TEXT), category (TEXT), account (TEXT), recurring (TEXT).
    Увага: витрати мають ВІД'ЄМНЕ значення (amount < 0), а доходи - ДОДАТНЕ (amount > 0).
    Приклад: SELECT sum(amount) FROM transactions WHERE category = 'coffee' AND date >= '2025-06-01'
    """
    try:
        results = execute_query(query)
        return json.dumps(results, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"Помилка виконання SQL: {str(e)}. Спробуй виправити синтаксис запиту."

@tool
def check_subscriptions() -> str:
    """
    Знаходить всі регулярні платежі (підписки), групує їх за продавцем (merchant)
    та показує дату ОСТАННЬОЇ транзакції.
    Критично важливо для пошуку "забутих" підписок (якщо остання транзакція була кілька місяців тому).
    """
    query = """
        SELECT merchant, 
               COUNT(*) as payment_count, 
               MAX(date) as last_payment_date, 
               MIN(amount) as typical_amount
        FROM transactions 
        WHERE recurring = 'True' OR recurring = 1
        GROUP BY merchant
        ORDER BY last_payment_date ASC
    """
    results = execute_query(query)
    return json.dumps(results, ensure_ascii=False, indent=2)

@tool
def analyze_delivery_habits() -> str:
    """
    Аналізує транзакції доставки (delivery) та повертає загальну суму,
    а також суму замовлень, зроблених ПІСЛЯ 21:00 (пізні/імпульсивні замовлення).
    Використовується для надання порад щодо економії.
    """
    query = """
        SELECT 
            COUNT(*) as total_orders,
            SUM(amount) as total_spent,
            SUM(CASE WHEN cast(strftime('%H', date) as integer) >= 21 THEN 1 ELSE 0 END) as late_night_orders,
            SUM(CASE WHEN cast(strftime('%H', date) as integer) >= 21 THEN amount ELSE 0 END) as late_night_spent
        FROM transactions 
        WHERE category = 'delivery'
    """
    results = execute_query(query)
    return json.dumps(results, ensure_ascii=False, indent=2)

# Список інструментів, який ми передамо Аналітику
ANALYST_TOOLS = [execute_sql, check_subscriptions, analyze_delivery_habits]