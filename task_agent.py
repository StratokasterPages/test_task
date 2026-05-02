from langchain.agents import create_agent
from langchain_ollama import ChatOllama


class TaskPlanner:
    def __init__(self):
        self.llm = ChatOllama(model='frob/qwen3.5-instruct:9b', temperature=0)
        self.system_prompt = """Ты планировщик задач для другого агента. Твоя задача - разбивать запрос пользователя на подзадачи
            Для создания подзадач используй информацию об инструментах которые у тебя есть.
            Каждая подзадача - вызов инструмента 
            
            Список инструментов:
            open_tab - открывает сайты в браузере. Параметры - link:str
            scan_page - сканирует текущую страницу. Ничего не принимает. 
            click_element - кликает по элементу на странице. Параметры - index: int
            type_into_field - Вводит текст в текстовое поле. Параметры - index: int, text: str
            read_element_text - читает текст внутри элемента. Параметры - index: int
            
            Возвращай всё в формате списка
            Пример:
             - Используй open_tab и передай ему ссылку которую надо открыть 
             - Просканируй страницу при помощи scan_page. Он вызывается без аргументов
             - И.Т.Д
            """


    def run(self,user_prompt:str):
        agent_instance = create_agent(self.llm,[],system_prompt=self.system_prompt)
        return agent_instance.invoke({"messages" : user_prompt})
