import os
from dotenv import load_dotenv, find_dotenv
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, AIMessage
from langgraph.prebuilt import create_react_agent
from app.tools import ANALYST_TOOLS
from app.state import AgentState

# 1. Знаходимо файл .env і ПРИМУСОВО перезаписуємо всі системні змінні
load_dotenv(find_dotenv(), override=True)

OPENROUTER_KEY = os.getenv("OPENAI_API_KEY")

# Жорстка перевірка: якщо ти випадково залишив "sk-pro" замість справжнього ключа
if not OPENROUTER_KEY or len(OPENROUTER_KEY) < 15:
    raise ValueError(f"🚨 Помилка! Знайдено некоректний ключ: '{OPENROUTER_KEY}'. Встав реальний довгий ключ від OpenRouter у файл .env!")

# 2. Прописуємо змінні напряму в os.environ.
# Це змусить внутрішній клієнт OpenAI 100% додати заголовок Authentication
os.environ["OPENAI_API_KEY"] = OPENROUTER_KEY
os.environ["OPENAI_API_BASE"] = "https://openrouter.ai/api/v1"

# 3. Ініціалізуємо моделі (тепер вони гарантовано візьмуть правильні ключі)
llm_fast = ChatOpenAI(model="openai/gpt-4o-mini", temperature=0)
llm_smart = ChatOpenAI(model="openai/gpt-4o-mini", temperature=0)

# ==========================================
# 1. SUPERVISOR (Диспетчер)
# ==========================================
class RouterOutput(BaseModel):
    reasoning: str = Field(description="Пояснення рішення")
    next_node: str = Field(description="'Data_Analyst' або 'END'")
    reply: str = Field(description="Текст для користувача, якщо next_node='END'. Інакше порожньо.")


def supervisor_node(state: AgentState):
    messages = state["messages"]

    system_prompt = """Ти - Supervisor фінансового помічника. Твоя задача проаналізувати запит користувача.
    1. Якщо запит про витрати, транзакції, підписки чи економію -> next_node: 'Data_Analyst'.
    2. Якщо це СКАРГА НА ШАХРАЙСТВО (Booking.com, AliExpress, невідомі платежі) -> next_node: 'END'. В reply напиши, що ти не можеш це скасувати, але радиш заблокувати картку і звернутися в саппорт.
    3. Якщо запит поза контекстом (купити акції, як варити борщ) -> next_node: 'END'. В reply ввічливо відмов.
    """

    # with_structured_output гарантує, що модель поверне JSON потрібного формату
    router = llm_fast.with_structured_output(RouterOutput)
    decision = router.invoke([SystemMessage(content=system_prompt)] + messages)

    if decision.next_node == "END":
        return {"messages": [AIMessage(content=decision.reply)], "next_node": "END"}
    else:
        return {"next_node": decision.next_node}


# ==========================================
# 2. DATA ANALYST (Дослідник БД)
# ==========================================
# Створюємо автономного агента з доступом до інструментів
analyst_agent = create_react_agent(llm_smart, tools=ANALYST_TOOLS)


def analyst_node(state: AgentState):
    messages = state["messages"]
    system_prompt = """Ти - Data Analyst. 
    Використовуй інструменти для вилучення даних з бази. Знайди точні суми та дати.
    Поверни сирі факти, результати SQL запитів та знайдені патерни."""

    # Передаємо повідомлення у міні-граф аналітика
    response = analyst_agent.invoke({"messages": [SystemMessage(content=system_prompt)] + messages})

    # Беремо останнє повідомлення (висновки аналітика) і зберігаємо в raw_data
    facts = response["messages"][-1].content

    return {"raw_data": facts, "next_node": "Financial_Coach"}


# ==========================================
# 3. FINANCIAL COACH (Синтезатор)
# ==========================================
def coach_node(state: AgentState):
    messages = state["messages"]
    raw_data = state.get("raw_data", "")

    system_prompt = f"""Ти - Financial Coach. Спілкуйся з користувачем дружньо, на 'ти', без менторського тону.

    ОСЬ ЗНАЙДЕНІ ДАНІ З БАЗИ:
    <data>
    {raw_data}
    </data>

    Твоя задача:
    1. Відповісти на запит користувача, спираючись ТІЛЬКИ на ці числа. Без галюцинацій.
    2. Якщо бачиш доставку пізно ввечері - порадь готувати вдома.
    3. Якщо бачиш стару підписку (наприклад Sportlife) - порадь скасувати її.
    Зроби пораду дієвою (actionable).
    """

    response = llm_smart.invoke([SystemMessage(content=system_prompt), messages[-1]])

    return {"messages": [response], "next_node": "END"}