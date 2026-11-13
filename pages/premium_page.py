from playwright.sync_api import expect
from pages.base_page import BasePage


class PremiumPage(BasePage):
    URL = f'{BasePage.BASE_URL}/premium'

    @property
    def heading(self):
        return self.page.get_by_text('Оформление подписки')

    @property
    def days_input(self):
        return self.page.locator('[name="day"]')

    @property
    def pay_button(self):
        return self.page.get_by_role('button', name='Перейти к оплате')

    @property
    def cancel_button(self):
        return self.page.get_by_role('button', name='Отменить подписку')

    @property
    def cancel_premium_question(self):
        return self.page.get_by_text('Вы уверены, что хотите отменить подписку?')

    @property
    def premium_canceled_message(self):
        return self.page.get_by_text('Вы отменили подписку')

    @property
    def price(self):
        return self.page.locator('.k_price_premium span')

    @property
    def premium_window(self):
        return self.page.locator("//div[@class='login__content profile k_page_main_premium']/descendant::div[@class ='profile-mobile-wrapper']")

    @property
    def price_per_day(self):
        return self.page.locator('.k_skidka_premium')

    @property
    def fire_icon(self):
        return self.page.locator('.k_info_line_premium>img')

    def should_be_premium_page(self):
        expect(self.page).to_have_url(f'{self.URL}')

    def input_valid_days(self, days='10'):
        self.days_input.type(days)

    def go_to_pay(self):
        self.pay_button.click()

    def should_have_correct_result_text(self, text):
        self.should_be_visible(self.page.get_by_text(text))

    def go_to_cancel_premium(self):
        self.cancel_button.click()
