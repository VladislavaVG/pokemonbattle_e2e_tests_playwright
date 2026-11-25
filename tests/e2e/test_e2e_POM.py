import allure
import pytest

from pages.card_page import CardPage
from pages.main_page import MainPage
from pages.payment_mistake_page import PaymentMistakePage
from pages.payment_success_page import PaymentSuccessPage
from pages.premium_page import PremiumPage
from pages.sms_page import SmsPage
from pages.trainer_page import TrainerPage
from tests.config.urls import PREMIUM_URL


@allure.suite("Тесты переходов на страницу")
class TestGoToPage:

    @allure.title('Тест перехода на страницу тренера')
    @pytest.mark.ui
    def test_go_to_trainer_page(self, login):

        main_page = MainPage(login)
        trainer_page = TrainerPage(login)

        with allure.step('Клик по логотипу тренера'):
            main_page.go_to_trainer_page()

        with allure.step('Проверка открытия страницы тренера'):
            trainer_page.should_be_trainer_page()

        with allure.step('Проверка наличия атрибута страницы тренера'):
            trainer_page.should_be_visible(trainer_page.trainer_name)

    @allure.title('Тест перехода на страницу премиума')
    def test_go_to_premium_page(self, cancel_premium, trainer):

        trainer_page = TrainerPage(trainer.page)
        premium_page = PremiumPage(trainer.page)

        with allure.step('Клик по кнопке Премиума'):
            trainer_page.go_to_premium_page()

        with allure.step('Проверка открытия страницы премиума'):
            premium_page.should_be_premium_page()

        with allure.step('Проверка наличия атрибута страницы премиума'):
            premium_page.should_be_visible(premium_page.heading)

    @allure.title('Тест на проверку активности ачивки «Начало большого пути»')
    def test_achievement_beginning(self, trainer):

        trainer_page = TrainerPage(trainer.page)

        with allure.step('Проверка наличия ачивки "Начало большого пути"'):
            trainer_page.should_be_visible(trainer_page.achievement_beginning)


@allure.suite("Тесты Премиума")
class TestPremium:
    @allure.title('Тест на покупку Премиума')
    @pytest.mark.parametrize('value, expected_url, final_text',
                            [
                                ('125', PaymentSuccessPage.URL, 'Премиум успешно подключен'),
                                ('300', PaymentMistakePage.URL, 'Оформление подписки'),
                                ('123', PaymentMistakePage.URL, 'Оформление подписки')
                            ],
                             ids=['успешная оплата', 'недостаток средств на карте', 'некорректный CVV'])
    def test_buy_premium(self, cancel_premium, premium, value, expected_url, final_text):

        premium_page = premium
        card_page = CardPage(premium.page)
        sms_page = SmsPage(premium.page)

        with allure.step('Ввод количества дней подписки'):
            premium_page.input_valid_days()

        with allure.step('Клик по кнопке "Перейти к оплате"'):
            premium_page.go_to_pay()

        with allure.step('Заполнение данных карты'):
            card_page.fill_card_data(card_cvv=value)

        with allure.step('Ожидание, что кнопка "Оплатить" доступна для клика'):
            card_page.should_be_enabled(card_page.buy_button)

        with allure.step('Ожидание проверки карты по луне и клик по кнопке "Оплатить"'):
            card_page.luhn_check()

        with allure.step('Ожидание перехода на страницу 3DS'):
            sms_page.should_be_sms_page()

        with allure.step('Ввод кода из смс'):
            sms_page.fill_code_input()

        with allure.step('Клик по кнопке "Оплатить"'):
            sms_page.buy_premium_after_sms()

        with allure.step('Проверка появившегося текста'):
            if expected_url == PaymentSuccessPage.URL:
                success_page = PaymentSuccessPage(sms_page.page)
                success_page.should_be_success_page()
                success_page.should_have_success_message()

            else:
                mistake_page = PaymentMistakePage(sms_page.page)
                mistake_page.should_be_mistake_page()
                mistake_page.should_have_mistake_message()

        with allure.step('Переход на страницу Премиума'):
            premium_page.open(PREMIUM_URL)

        with allure.step('Проверка статуса Премиума'):
            premium_page.should_have_correct_result_text(final_text)

    @allure.title('Тест на отмену Премиума')
    @pytest.mark.ui
    def test_cancel_premium(self, buy_premium, premium):

        premium_page = premium

        with allure.step('Ожидание доступности кнопки "Отменить подписку" для клика'):
            premium_page.should_be_enabled(premium_page.cancel_button)

        with allure.step('Клик по кнопке отмены подписки'):
            premium_page.go_to_cancel_premium()

        with allure.step('Ожидание открытия окна подтверждения отмены подписки'):
            premium_page.should_be_visible(premium_page.cancel_premium_question)

        with allure.step('Клик по кнопке отмены подписки'):
            premium_page.go_to_cancel_premium()

        with allure.step('Ожидание текста об успешности отмены подписки'):
            premium_page.should_be_visible(premium_page.premium_canceled_message)

        with allure.step('Обновление страницы Премиума'):
            premium_page.open(PREMIUM_URL)

        with allure.step('Проверка того, что премиум действительно не активен'):
            premium_page.should_be_visible(premium_page.heading)

# Необязательные задания
    @allure.title('Тест на расчет стоимости')
    @pytest.mark.parametrize('days',
                             [10, 29, 30, 31, 100, 179, 180, 181, 220, 364, 365, 366, 500],
                             ids=['10 дней', '29 дней', '30 дней', '31 день', '100 дней', '179 дней', '180 дней',
                                  '181 день', '220 дней', '364 дня', '365 дней', '366 дней', '500 дней'])
    def test_price(self, cancel_premium, premium, days):

        premium_page = premium

        with allure.step('Ввод количества дней подписки'):
            premium_page.input_valid_days(days=str(days))

        with allure.step('Ожидание, что кнопка "Перейти к оплате" доступна для клика'):
            premium_page.should_be_enabled(premium_page.pay_button)

        if days < 30:
            expect_price = days * 100
        elif 30 <= days < 180:
            expect_price = days * 95
        elif 180 <= days < 365:
            expect_price = days * 90
        else:
            expect_price = days * 85

        with allure.step('Проверка расчета стоимости'):
            premium_page.should_have_text(premium_page.price, f'{expect_price:,}'.replace(",", " "))


@allure.suite('Тесты на валидацию')
class TestCardValidation:
    @allure.title('Тест на валидацию номера карты')
    @pytest.mark.ui
    @pytest.mark.parametrize('value',
                             ['4111111111111', '4111111111111112'],
                             ids=['некорректная длина номера карты', 'номер карты не проходит по Луне'])
    def test_card_number_validation(self, cancel_premium, premium, value):

        premium_page = premium
        card_page = CardPage(premium.page)

        with allure.step('Ввод количества дней подписки'):
            premium_page.input_valid_days()

        with allure.step('Клик по кнопке "Перейти к оплате"'):
            premium_page.go_to_pay()

        with allure.step('Заполнение данных карты'):
            card_page.fill_card_data(card_number=value)

        with allure.step('Проверка ошибки при вводе некорректного номера карты'):
            card_page.should_be_visible(card_page.card_number_error)
            card_page.should_contain_class(card_page.buy_button, 'disable')

    @allure.title('Тест на валидацию даты карты')
    @pytest.mark.parametrize('value',
                             ['01/36', '01/25'],
                             ids=['дата карты дальше 2035 года', 'дата карты в прошлом'])
    def test_card_date_validation(self, cancel_premium, premium, value):

        premium_page = premium
        card_page = CardPage(premium.page)

        with allure.step('Ввод количества дней подписки'):
            premium_page.input_valid_days()

        with allure.step('Клик по кнопке "Перейти к оплате"'):
            premium_page.go_to_pay()

        with allure.step('Заполнение данных карты'):
            card_page.fill_card_data(card_actual=value)

        with allure.step('Проверка ошибки при вводе некорректной даты'):
            card_page.should_be_visible(card_page.card_actual_error)
            card_page.should_contain_class(card_page.buy_button, 'disable')
