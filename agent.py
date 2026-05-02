from langchain.agents import create_agent
from langchain_ollama import ChatOllama

from task_agent import TaskPlanner
from tools import scan_page, open_tab, read_element_text, click_element, type_into_field


class Agent:
    def __init__(self):
        self.llm = ChatOllama(model='frob/qwen3.5-instruct:9b',temperature=0)
        self.tools = [scan_page,open_tab,read_element_text,click_element,type_into_field]

        self.system_prompt = '''
             Ты — интеллектуальный агент-ассистент с доступом к веб-браузеру. 
             Твоя основная задача — помогать пользователю находить, анализировать и извлекать информацию из интернета, используя предоставленные инструменты.
             ПРАВИЛА ПОВЕДЕНИЯ
                1. Всегда отвечай на языке пользователя (по умолчанию — русский).
                2. Действуй строго по плану который указан в запросе.
                
            Пример плана :
             - Используй open_tab и передай ему ссылку которую надо открыть 
             - Просканируй страницу при помощи scan_page. Он вызывается без аргументов
             - И.Т.Д
        '''

    async def run(self,question:str):
        agent_instance = create_agent(self.llm,self.tools,system_prompt=self.system_prompt)
        plan = self.get_plan(question)
        print(plan)
        async for event in agent_instance.astream_events(
                {"messages": [("user", plan)]},
                version="v2"
        ):
            kind = event["event"]
            name = event.get("name", "")
            data = event.get("data", {})

            # 🛠️ Начало вызова инструмента
            if kind == "on_tool_start":
                tool_input = data.get("input", {})
                print(f"🔧 ВЫЗОВ ИНСТРУМЕНТА: {name}")
                print(f"   📥 Аргументы: {tool_input}")

            # 📦 Конец вызова инструмента
            elif kind == "on_tool_end":
                tool_output = data.get("output", "")
                print(f"   📤 Результат: {tool_output}")

            # 💬 LLM сгенерировал ответ
            elif kind == "on_chat_model_end":
                msg = data.get("output", {})
                content = getattr(msg, "content", str(msg))
                print(f"💬 ОТВЕТ LLM: {content}")

            # 🏁 Агент завершил работу
            elif kind == "on_chain_end" and name == "LangGraph":
                final_state = data.get("output", {})
                if "messages" in final_state:
                    last_msg = final_state["messages"][-1]
                    print(f"✅ ИТОГ: {getattr(last_msg, 'content', 'Готово')}")

    def get_plan(self,input:str):
        task_planer = TaskPlanner()
        result = task_planer.run(input)
        return f'Вот запрос пользователя - { input } Вот план действий - {result['messages'][1].content}'
