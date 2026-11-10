from playwright.sync_api import expect
from pages.base_page import BasePage

from tests.data.card import card_data


class SmsPage(BasePage):
    URL = f'{BasePage.BASE_URL}/payment_3ds'

    @property
    def code_input(self):
        return self.page.get_by_placeholder('00000')

    @property
    def buy_button(self):
        return self.page.get_by_role('button', name='Оплатить')

    def should_be_sms_page(self):
        expect(self.page).to_have_url(f'{self.URL}')

    def fill_code_input(self, code_input=card_data["details"]["secure_code"]):
        self.code_input.type(code_input)

    def buy_premium_after_sms(self):
        self.buy_button.click()
