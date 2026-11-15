import re

from playwright.sync_api import expect
from pages.base_page import BasePage
from tests.data.card import card_data


class CardPage(BasePage):
    URL = f'{BasePage.BASE_URL}/payment/0'

    @property
    def card_number_input(self):
        return self.page.get_by_placeholder('0000 0000 0000 0000')

    @property
    def card_actual_input(self):
        return self.page.get_by_placeholder('00/00')

    @property
    def card_cvv_input(self):
        return self.page.get_by_role('textbox', name='000', exact=True)

    @property
    def card_name_input(self):
        return self.page.get_by_placeholder('GERMAN DOLNIKOV')

    @property
    def buy_button(self):
        return self.page.get_by_role('button', name='Оплатить')

    @property
    def card_number_error(self):
        return self.page.get_by_text('Неверный номер карты')

    @property
    def card_actual_error(self):
        return self.page.get_by_text('Неверный срок')

    @property
    def card_page_content(self):
        return self.page.locator('.payment_form_card_form')

    def go_to_sms(self):
        self.buy_button.click()

    def fill_card_data(self,
                       card_number=card_data["details"]["card_number"],
                       card_actual=card_data["details"]["card_actual"],
                       card_cvv=card_data["details"]["card_cvv"],
                       card_name=card_data["details"]["card_name"]
                       ):
        self.card_number_input.press_sequentially(card_number, delay=100)
        self.card_actual_input.fill(card_actual)
        self.card_cvv_input.fill(card_cvv)
        self.card_name_input.type(card_name)

    def luhn_check(self):
        with self.page.expect_response(lambda response: 'luhn_check' in response.url and response.status == 200):
            self.page.wait_for_timeout(1000)
            self.go_to_sms()

    def should_be_card_page(self):
        expect(self.page).to_have_url(self.URL)
