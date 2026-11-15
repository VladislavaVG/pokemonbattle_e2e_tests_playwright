import re

from playwright.sync_api import Page, Locator, expect


class BasePage:

    BASE_URL = 'https://pokemonbattle.ru'

    def __init__(self, page: Page, timeout: int = 5000):
        self.page = page
        self.timeout = timeout

    def open(self, url: str):
        self.page.goto(url)

    def should_be_visible(self, locator: Locator):
        expect(locator).to_be_visible(timeout=self.timeout)

    def should_not_be_visible(self, locator: Locator):
        expect(locator).not_to_be_visible(timeout=self.timeout)

    def should_have_text(self, locator: Locator, text: str):
        expect(locator).to_have_text(text, timeout=self.timeout)

    def should_contain_text(self, locator: Locator, text: str):
        expect(locator).to_contain_text(text, timeout=self.timeout)

    def should_contain_class(self, locator: Locator, text: str):
        expect(locator).to_have_class(re.compile(rf'.*\b{re.escape(text)}\b.*'),
                                      timeout=self.timeout)

    def should_be_enabled(self, locator: Locator):
        expect(locator).to_be_enabled(timeout=self.timeout)

    def should_not_contain_class(self, locator: Locator, class_name: str, timeout=5000):
        expect(locator).not_to_have_class(
            re.compile(rf'.*\b{re.escape(class_name)}\b.*'),
            timeout=timeout
        )

    def click(self):
        self.page.mouse.click(10, 10)
