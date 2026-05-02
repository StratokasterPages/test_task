from langchain.tools import tool,BaseTool
from selenium import webdriver
from page_inspector import PageInspector

inspector = PageInspector(driver=webdriver.Chrome())

@tool
def scan_page() -> str:
    """Сканирует текущую страницу. Всегда вызывайте после загрузки/кликов. Возвращает нумерованный список элементов."""
    return inspector.scan_page()


@tool
def click_element(index: int) -> str:
    """Кликает на элемент по индексу из результата scan_page."""
    return inspector.click(index)


@tool
def type_into_field(index: int, text: str) -> str:
    """Вводит текст в поле по индексу из scan_page."""
    return inspector.type_text(index, text)


@tool
def read_element_text(index: int) -> str:
    """Читает видимый текст или значение поля по индексу."""
    return inspector.get_text(index)

@tool
def open_tab(link:str):
    """Позволяет открывать новую вкладку в браузере"""
    inspector.driver.get(link)