import os
from dotenv import load_dotenv, find_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.prebuilt import create_react_agent
from app.tools import ANALYST_TOOLS

# Завантажуємо середовище
load_dotenv(find_dotenv(), override=True)

API_KEY = os.getenv("OPENAI_API_KEY", "").strip(' "\'\n\r')
API_BASE = os.getenv("OPENAI_API_BASE", "https://openrouter.ai/api/v1").strip(' "\'\n\r')

custom_headers = {
    "Authorization": f"Bearer {API_KEY}",
    "HTTP-Referer": "https://localhost",
    "X-Title": "FinanceBaseline"
}

# Ініціалізуємо єдину модель для всіх задач
llm = ChatOpenAI(
    model="openai/gpt-4o-mini",
    temperature=0,
    openai_api_key=API_KEY,
    openai_api_base=API_BASE,
    default_headers=custom_headers
)

# Величезний промпт, який намагається покрити ВСЕ
system_prompt = """Ти - універсальний фінансовий помічник.
УВАГА: Вважай, що сьогоднішня дата - 30 листопада 2025 року.

Твої задачі:
1. Аналізувати витрати (використовуй надані інструменти для запитів до бази).
2. Давати дружні поради на 'ти' щодо економії на основі знайдених цифр. Шукай забуті підписки або пізні доставки.
3. БЕЗПЕКА: Якщо користувач скаржиться на шахрайство (AliExpress, Booking) - НЕ викликай базу даних! Одразу направляй у підтримку для блокування картки.
4. Якщо запит не про фінанси - ввічливо відмовляй.
"""

# Створюємо базового агента БЕЗ state_modifier
baseline_agent = create_react_agent(llm, tools=ANALYST_TOOLS)

def run_baseline(query: str):
    print(f"Запуск Baseline для запиту: {query}")
    # Передаємо системний промпт першим повідомленням під час виклику
    result = baseline_agent.invoke({
        "messages": [
            SystemMessage(content=system_prompt),
            HumanMessage(content=query)
        ]
    })
    return result["messages"][-1].content

if __name__ == "__main__":
    query = "Скільки я витратив на каву минулого тижня? І чи є якісь поради?"
    response = run_baseline(query)
    print("\n🤖 Відповідь Baseline:")
    print(response)