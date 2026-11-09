from playwright.sync_api import expect
from pages.base_page import BasePage
from tests.data.constants import my_trainer_id


class MainPage(BasePage):

    URL = BasePage.BASE_URL

    @property
    def trainer_badge(self):
        return self.page.get_by_role('link', name='ID ' + my_trainer_id + ' логотип')

    def should_be_main_page(self):
        expect(self.page).to_have_url(f'{self.URL}/')

    def go_to_trainer_page(self):
        self.trainer_badge.click()
