from playwright.sync_api import expect
from pages.base_page import BasePage
from tests.data.constants import my_trainer_id, my_name


class TrainerPage(BasePage):
    URL = f'{BasePage.BASE_URL}/trainer/{my_trainer_id}'

    @property
    def premium_button(self):
        return self.page.locator("[data-qa='premium']")

    @property
    def achievement_beginning(self):
        return self.page.locator('#beginning')

    @property
    def achievements(self):
        return self.page.locator('.achievements_icon')

    @property
    def trainer_badge(self):
        return self.page.get_by_role('link', name='ID ' + my_trainer_id + ' логотип')

    @property
    def trainer_name(self):
        return self.page.get_by_role('heading', name=my_name)

    @property
    def trainer_card(self):
        return self.page.locator('.single_page_body_content_inner_box')

    @property
    def pokebols_count(self):
        return self.page.locator("//span[text()='Покеболы']/following-sibling::*")

    @property
    def level_count(self):
        return self.page.locator("//span[text()='Уровень']/following-sibling::*")

    @property
    def line(self):
        return self.page.locator('.single_page_body_content_inner_top_list_attr_one_slide')

    @property
    def copy_button(self):
        return self.page.locator('.single_page_body_content_inner_top .copy_number_button')

    def should_be_trainer_page(self):
        expect(self.page).to_have_url(f'{self.URL}')

    def go_to_premium_page(self):
        self.premium_button.click()
