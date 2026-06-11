from app.graph import app as crew_app
from app.baseline import run_baseline
from langchain_core.messages import HumanMessage

golden_set = [
    "Скільки я витратив на каву минулого тижня?",
    "Які мої витрати на підписки за останній рік?",
    "Як зекономити 200 доларів цього місяця?",
    "Що за транзакція на 890 доларів у Booking.com?",
    "Порахуй витрати на delivery за червень 2025."
]

def run_eval():
    print("🚀 Починаю оцінку Multi-Agent vs Baseline...")
    for query in golden_set:
        print(f"\nТест: {query}")
        # Проганяємо Crew
        crew_app.invoke({"messages": [HumanMessage(content=query)]})
        # Проганяємо Baseline
        run_baseline(query)
    print("\n✅ Всі тести прогнано. Перевір дашборд LangSmith!")

if __name__ == "__main__":
    run_eval()