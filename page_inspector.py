import time
from typing import Dict
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement

class PageInspector:
    def __init__(self, driver):
        self.driver = driver
        self._cache: Dict[int, WebElement] = {}

    def scan_page(self) -> str:
        """Сканирует страницу и возвращает нумерованный список интерактивных элементов."""
        self._cache.clear()

        # Ищем все потенциально интерактивные элементы
        selector = "a, button, input, textarea, select, [role='button'], [onclick], [data-qa]"
        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)

        summary = []
        idx = 0
        for el in elements:
            try:
                if not el.is_displayed() or el.size["height"] == 0:
                    continue

                tag = el.tag_name
                text = (el.text or "").strip()[:80]

                # Собираем полезные атрибуты
                attrs = {}
                for attr in ["id", "name", "aria-label", "aria-role", "placeholder", "href", "type", "data-qa"]:
                    val = el.get_attribute(attr)
                    if val and len(val) < 100:
                        attrs[attr] = val

                self._cache[idx] = el
                attr_str = " | ".join(f'{k}="{v}"' for k, v in attrs.items())
                line = f"[{idx}] <{tag}> {text}".strip()
                if attr_str:
                    line += f" | {attr_str}"
                summary.append(line)
                idx += 1
            except Exception:
                continue

            if idx >= 40:  # Ограничиваем, чтобы не перегрузить контекст LLM
                summary.append("... (ещё >40 элементов, скрольте или уточните запрос)")
                break

        return "📄 ИНТЕРАКТИВНЫЕ ЭЛЕМЕНТЫ:\n" + "\n".join(summary)

    def click(self, idx: int) -> str:
        el = self._cache.get(idx)
        if not el: return f"❌ Элемент [{idx}] не найден. Вызовите scan_page."
        try:
            if el.is_displayed():
                el.click()
                time.sleep(1.5)
                return f"✅ Клик по [{idx}] выполнен."
            return f"⚠️ Элемент [{idx}] не виден на экране."
        except Exception as e:
            return f"❌ Ошибка клика [{idx}]: {str(e)}"

    def type_text(self, idx: int, text: str) -> str:
        el = self._cache.get(idx)
        if not el: return f"❌ Элемент [{idx}] не найден."
        try:
            el.clear()
            el.send_keys(text)
            return f"✅ Ввод в [{idx}]: '{text[:50]}...'"
        except Exception as e:
            return f"❌ Ошибка ввода в [{idx}]: {str(e)}"

    def get_text(self, idx: int) -> str:
        el = self._cache.get(idx)
        if not el: return f"❌ Элемент [{idx}] не найден."
        try:
            return f"📝 Текст [{idx}]: {(el.text or el.get_attribute('value'))[:200]}"
        except Exception as e:
            return f"❌ Ошибка чтения [{idx}]: {str(e)}"