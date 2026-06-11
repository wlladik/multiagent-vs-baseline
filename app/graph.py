from langgraph.graph import StateGraph, END
from app.state import AgentState
from app.agents import supervisor_node, analyst_node, coach_node
import os

# Ініціалізуємо граф нашим станом
workflow = StateGraph(AgentState)

# 1. Додаємо вузли (наших агентів)
workflow.add_node("Supervisor", supervisor_node)
workflow.add_node("Data_Analyst", analyst_node)
workflow.add_node("Financial_Coach", coach_node)

# 2. Встановлюємо точку входу (хто першим отримує повідомлення)
workflow.set_entry_point("Supervisor")

# 3. Налаштовуємо маршрутизацію (Conditional Edges)
# Диспетчер вирішує: йти до Аналітика або закінчити роботу (якщо фрод/спам)
workflow.add_conditional_edges(
    "Supervisor",
    lambda state: state["next_node"],
    {
        "Data_Analyst": "Data_Analyst",
        "END": END
    }
)

# 4. Налаштовуємо прямі переходи (Normal Edges)
# Після Аналітика завжди йде Коуч, а після Коуча - кінець.
workflow.add_edge("Data_Analyst", "Financial_Coach")
workflow.add_edge("Financial_Coach", END)

# 5. Компілюємо граф у готовий застосунок
app = workflow.compile()

# Тестовий запуск (якщо запустити цей файл напряму)
if __name__ == "__main__":
    from langchain_core.messages import HumanMessage
    from dotenv import load_dotenv

    load_dotenv()  # Завантажуємо .env

    # Тестовий запит (має піти по повному ланцюжку)
    query = "Скільки я витратив на каву в жовтні 2025 року? І чи є якісь поради?"
    print(f"👤 Запит: {query}\n")

    # Запускаємо граф
    result = app.invoke({"messages": [HumanMessage(content=query)]})

    print("🤖 Відповідь Коуча:")
    print(result["messages"][-1].content)