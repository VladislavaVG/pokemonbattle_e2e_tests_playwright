from playwright.sync_api import expect
from pages.base_page import BasePage


class PaymentSuccessPage(BasePage):
    URL = f'{BasePage.BASE_URL}/payment_success'

    @property
    def success_message(self):
        return self.page.get_by_text('Покупка прошла успешно')

    def should_be_success_page(self):
        expect(self.page).to_have_url(f'{self.URL}')

    def should_have_success_message(self):
        self.should_be_visible(self.success_message)
