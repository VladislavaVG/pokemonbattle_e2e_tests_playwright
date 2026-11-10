from playwright.sync_api import expect
from pages.base_page import BasePage


class PaymentMistakePage(BasePage):
    URL = f'{BasePage.BASE_URL}/payment_mistake'

    @property
    def mistake_message(self):
        return self.page.get_by_text('При оплате произошла ошибка')

    def should_be_mistake_page(self):
        expect(self.page).to_have_url(f'{self.URL}')

    def should_have_mistake_message(self):
        self.should_be_visible(self.mistake_message)
