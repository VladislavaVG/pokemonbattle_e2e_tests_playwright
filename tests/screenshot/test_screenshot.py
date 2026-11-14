import re
from logging import disable

from playwright.sync_api import expect

import pytest

import allure
from pytest_playwright_snapshot.plugin import assert_snapshot


@allure.suite('Скриншотные тесты')
class TestScreenshot:
    @allure.title('Тест на карточку тренера')
    def test_trainer_card(self, trainer, assert_snapshot):
        trainer_page = trainer

        with allure.step('Проверка видимости карточки тренера'):
            trainer_page.should_be_visible(trainer_page.trainer_card)

        with allure.step('Проверка прогрузки ачивки "Начало"'):
            expect(trainer_page.achievement_beginning).to_have_class(re.compile(r"\bactive\b"))

        with allure.step('Проверка доступности кнопки копирования id'):
            trainer_page.should_be_visible(trainer_page.copy_button)
            trainer_page.should_be_enabled(trainer_page.copy_button)
            expect(trainer_page.copy_button).to_have_css('opacity', '1')

        with allure.step('Создание скриншота карточки тренера'):
            trainer_card_screenshot = trainer_page.trainer_card.screenshot(
                animations='disabled',
                mask = [
                    trainer_page.achievements,
                    trainer_page.pokebols_count,
                    trainer_page.level_count,
                    trainer_page.line
                       ],
                caret='hide'
            )

        with allure.step('Проверка соответствия скриншота эталону'):
            assert_snapshot(trainer_card_screenshot,
                            'trainer_card.png',
                            threshold=0.1)

    @allure.title('Тест на расчет стоимости')
    @pytest.mark.parametrize('days, screenshot_name',
                             [(10, '10_days_100.png'),
                              (29, '29_days_100.png'),
                              (30, '30_days_95.png'),
                              (31, '31_days_95.png'),
                              (100, '100_days_95.png'),
                              (179, '179_days_95.png'),
                              (180, '180_days_90.png'),
                              (181, '181_days_90.png'),
                              (220, '220_days_90.png'),
                              (364, '364_days_90.png'),
                              (365, '365_days_85.png'),
                              (366, '366_days_85.png'),
                              (500, '500_days_85.png')
                              ],
                             ids=['10 дней', '29 дней', '30 дней', '31 день', '100 дней', '179 дней', '180 дней',
                                  '181 день', '220 дней', '364 дня', '365 дней', '366 дней', '500 дней'])
    def test_price_window(self, cancel_premium, premium, days, screenshot_name, assert_snapshot):

        premium_page = premium

        with allure.step('Ввод количества дней подписки'):
            premium_page.input_valid_days(days=str(days))

        with allure.step('Ожидание, что стоимость за день появилась'):
            expect(premium_page.price_per_day).to_have_attribute("style", "")

        with allure.step('Ожидание, что кнопка "Перейти к оплате" доступна для клика'):
            premium_page.should_be_enabled(premium_page.pay_button)

        with allure.step('Ожидание, что иконки огонька появились'):
            expect(premium_page.fire_icon).to_have_count(2)
            for i in premium_page.fire_icon.all():
                premium_page.should_be_visible(i)
                expect(i).to_have_js_property('complete', True, timeout=10000)
                expect(i).to_have_js_property('width', 16)

        with allure.step('Создание скриншота окна Премиума'):
            premium_window_screenshot = premium_page.premium_window.screenshot(
                caret='hide'
            )

        with allure.step('Проверка соответствия скриншота эталону'):
            assert_snapshot(premium_window_screenshot, screenshot_name)


@allure.suite('Тесты на форму оплаты')
class TestPaymentForm:
    @allure.title('Тест на пустую форму оплаты')
    def test_empty_form(self, cancel_premium, card, assert_snapshot):
        card_page = card

        with allure.step('Создание скриншота пустой формы оплаты'):
            empty_form_screenshot = card_page.card_page_content.screenshot(
                caret='hide'
            )

        with allure.step('Проверка соответствия скриншота эталону'):
            assert_snapshot(empty_form_screenshot, 'empty_form_screenshot.png')

    @allure.title('Тест на корректно заполненную форму оплаты')
    def test_valid_filled_form(self, cancel_premium, card, assert_snapshot):
        card_page = card

        with allure.step('Заполнение данных карты'):
            card_page.fill_card_data()
            card_page.click()

        with allure.step('Проверка, что ошибки номера карты нет'):
            card_page.should_not_be_visible(card_page.card_number_error)

        with allure.step('Проверка, что ошибки даты карты нет'):
            card_page.should_not_be_visible(card_page.card_actual_error)

        with allure.step('Ожидание, что кнопка "Оплатить" доступна для клика'):
            card_page.should_be_enabled(card_page.buy_button)

        with allure.step('Ожидание, что у кнопки нет класса disable'):
            card_page.should_not_contain_class(card_page.buy_button, 'disable')

        with allure.step('Создание скриншота корректно заполненной формы оплаты'):
            valid_filled_form_screenshot = card_page.card_page_content.screenshot(
                caret='hide'
            )

        with allure.step('Проверка соответствия скриншота эталону'):
            assert_snapshot(valid_filled_form_screenshot, 'valid_filled_form_screenshot.png')

    @allure.title('Тест на некорректно заполненную форму оплаты')
    @pytest.mark.parametrize('element, text, error_msg, screenshot_name',
                             [
                                 ('card_number_input', '0000000000000000', 'card_number_error', 'invalid_card_number.png'),
                                 ('card_actual_input', '11/11', 'card_actual_error', 'invalid_actual_number.png')
                             ],
                             ids=['неверный номер карты', 'неверная дата карты'])
    def test_buy_form(self, cancel_premium, card, element, text, error_msg, screenshot_name, assert_snapshot):

        card_page = card

        with allure.step('Ввод некорректных данных'):
            getattr(card_page, element).type(text)
            card_page.click()

        with allure.step('Ожидание появления текста ошибки'):
            card_page.should_be_visible(getattr(card_page, error_msg))
            expect(getattr(card_page, error_msg)).to_have_css('opacity', '1')
            expect(getattr(card_page, error_msg)).to_have_attribute("style", "")

        with allure.step('Создание скриншота формы оплаты с некорректно заполненным параметром'):
            buy_form_screenshot = card_page.card_page_content.screenshot(
                caret='hide'
            )

        with allure.step('Проверка соответствия скриншота эталону'):
            assert_snapshot(buy_form_screenshot, screenshot_name)
