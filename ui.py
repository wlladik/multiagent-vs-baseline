import streamlit as st
import time
from langchain_core.messages import HumanMessage
from app.graph import app as crew_app
from app.baseline import run_baseline

# Налаштування сторінки
st.set_page_config(page_title="Personal Finance Coach", page_icon="💰", layout="centered")

st.title("💰 Personal Finance Coach")
st.markdown("AI-помічник для аналізу твоїх витрат та пошуку інсайтів.")

# Бічна панель (Sidebar)
st.sidebar.title("⚙️ Налаштування")
architecture = st.sidebar.radio(
    "Обери архітектуру:",
    ["Multi-Agent Crew", "Single-Agent Baseline"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("💡 **Приклади запитів:**")
st.sidebar.markdown("- *Скільки я витратив на каву минулого тижня?*")
st.sidebar.markdown("- *Де можна зекономити 200 доларів цього місяця?*")
st.sidebar.markdown("- *Що за дивна транзакція на Booking.com?*")

# Ініціалізація історії чату
if "messages" not in st.session_state:
    st.session_state.messages = []

# Вивід історії повідомлень
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Поле вводу
if prompt := st.chat_input("Напиши своє питання..."):
    # Додаємо питання користувача в інтерфейс
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Генеруємо відповідь
    with st.chat_message("assistant"):
        with st.spinner("Збираю дані та аналізую..."):
            start_time = time.time()

            try:
                if architecture == "Multi-Agent Crew":
                    # Запуск через LangGraph
                    result = crew_app.invoke({"messages": [HumanMessage(content=prompt)]})
                    answer = result["messages"][-1].content
                else:
                    # Запуск через Baseline
                    answer = run_baseline(prompt)
            except Exception as e:
                answer = f"🚨 Сталася помилка: {e}"

            end_time = time.time()
            latency = end_time - start_time

            # Виводимо текст
            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})

            # Розгортуваний блок з метриками (як того вимагає ТЗ)
            with st.expander("📊 Trace & Метрики"):
                st.write(f"**Архітектура:** {architecture}")
                st.write(f"**Latency (час виконання):** {latency:.2f} секунд")
                st.info("Детальну розбивку токенів (cost_per_task) та логіку інструментів дивись у LangSmith.")