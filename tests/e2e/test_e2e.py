import allure
import pytest

from tests.config.urls import BASE_URL, PREMIUM_URL
from tests.data.card import card_data
from tests.data.constants import my_trainer_id, my_name
from playwright.sync_api import expect


@allure.suite("Тесты переходов на страницу")
class TestGoToPage:

    @allure.title('Тест перехода на страницу тренера')
    def test_go_to_trainer_page(self, page, login):

        with allure.step('Клик по логотипу тренера'):
            page.get_by_role('link', name='ID ' + my_trainer_id + ' логотип').click()

        with allure.step('Проверка открытия страницы тренера'):
            expect(page).to_have_url(BASE_URL + 'trainer/' + my_trainer_id)

        with allure.step('Проверка наличия атрибута страницы тренера'):
            expect(page.get_by_role('heading', name=my_name)).to_be_visible()

    @allure.title('Тест перехода на страницу премиума')
    def test_go_to_premium_page(self, cancel_premium, page, login):

        with allure.step('Клик по логотипу тренера'):
            page.get_by_role('link', name='ID ' + my_trainer_id + ' логотип').click()

        with allure.step('Проверка открытия страницы тренера'):
            expect(page).to_have_url(BASE_URL + 'trainer/' + my_trainer_id)

        with allure.step('Проверка наличия атрибута страницы тренера'):
            expect(page.get_by_role('heading', name=my_name)).to_be_visible()

        with allure.step('Клик по кнопке Премиума'):
            page.locator("[data-qa='premium']").click()

        with allure.step('Проверка открытия страницы премиума'):
            expect(page).to_have_url(BASE_URL + 'premium')

        with allure.step('Проверка наличия атрибута страницы премиума'):
            expect(page.get_by_text('Оформление подписки')).to_be_visible()

    @allure.title('Тест на проверку активности ачивки «Начало большого пути»')
    def test_achievement_beginning(self, page, login):

        with allure.step('Клик по логотипу тренера'):
            page.get_by_role('link', name='ID ' + my_trainer_id + ' логотип').click()

        with allure.step('Проверка открытия страницы тренера'):
            expect(page).to_have_url(BASE_URL + 'trainer/' + my_trainer_id)

        with allure.step('Проверка наличия атрибута страницы тренера'):
            expect(page.get_by_role('heading', name=my_name)).to_be_visible()

        with allure.step('Проверка наличия ачивки "Начало большого пути"'):
            expect(page.locator('#beginning')).to_be_visible()


@allure.suite("Тесты Премиума")
class TestPremium:
    @allure.title('Тест на покупку Премиума')
    @pytest.mark.parametrize('value, expected_text, final_text',
                            [
                                ('125', 'Покупка прошла успешно', 'Премиум успешно подключен'),
                                ('300', 'При оплате произошла ошибка', 'Оформление подписки'),
                                ('123', 'При оплате произошла ошибка', 'Оформление подписки')
                            ],
                             ids=['успешная оплата', 'недостаток средств на карте', 'некорректный CVV'])
    def test_buy_premium(self, cancel_premium, premium, value, expected_text, final_text):

        # with allure.step('Ожидание видимости поля с количеством дней'):
        #     expect(premium.locator('[name="day"]')).to_be_visible()

        with allure.step('Ввод количества дней подписки'):
            premium.locator('[name="day"]').fill('10')

        with allure.step('Клик по кнопке "Перейти к оплате"'):
            premium.get_by_role('button', name='Перейти к оплате').click()

        with allure.step('Заполнение данных карты'):
            premium.get_by_placeholder('0000 0000 0000 0000').fill(card_data["details"]["card_number"])
            premium.get_by_placeholder('00/00').fill(card_data["details"]["card_actual"])
            premium.get_by_role('textbox', name='000', exact=True).fill(value)
            premium.get_by_placeholder('GERMAN DOLNIKOV').type(card_data["details"]["card_name"])

        with allure.step('Ожидание, что кнопка "Оплатить" доступна для клика'):
            expect(premium.get_by_role('button', name='Оплатить')).to_be_enabled()

        with allure.step('Ожидание проверки карты по луне и клик по кнопке "Оплатить"'):
            with premium.expect_response(lambda response: 'luhn_check' in response.url and response.status == 200):
                with allure.step('Клик по кнопке "Оплатить"'):
                    premium.wait_for_timeout(1000)
                    premium.get_by_role('button', name='Оплатить').click()

        with allure.step('Ожидание перехода на страницу 3DS'):
            expect(premium).to_have_url(BASE_URL + 'payment_3ds')

        # with allure.step('Ожидание появления поля ввода кода смс'):
        #     expect(premium.get_by_role('textbox', name='00000', exact=True)).to_be_visible()

        with allure.step('Ввод кода из смс'):
            premium.get_by_placeholder('00000').type(card_data["details"]["secure_code"])

        # with allure.step('Ожидание, что кнопка "Оплатить" доступна для клика'):
        #     expect(premium.get_by_role('button', name='Оплатить')).to_be_enabled()

        with allure.step('Клик по кнопке "Оплатить"'):
            premium.get_by_role('button', name='Оплатить').click()

        with allure.step('Ожидание появления текста'):
            expect(premium.get_by_text(expected_text)).to_be_visible()

        with allure.step('Переход на страницу Премиума'):
            premium.goto(PREMIUM_URL)

        with allure.step('Проверка статуса Премиума'):
            expect(premium.get_by_text(final_text)).to_be_visible()

    @allure.title('Тест на отмену Премиума')
    def test_cancel_premium(self, buy_premium, premium):

        with allure.step('Ожидание доступности кнопки "Отменить подписку" для клика'):
            expect(premium.get_by_role('button', name='Отменить подписку')).to_be_enabled()

        with allure.step('Клик по кнопке отмены подписки'):
            premium.get_by_role('button', name='Отменить подписку').click()

        with allure.step('Ожидание открытия окна подтверждения отмены подписки'):
            expect(premium.get_by_text('Вы уверены, что хотите отменить подписку?')).to_be_visible()

        with allure.step('Клик по кнопке отмены подписки'):
            premium.get_by_role('button', name='Отменить подписку').click()

        with allure.step('Ожидание текста об успешности отмены подписки'):
            expect(premium.get_by_text('Вы отменили подписку')).to_be_visible()

        with allure.step('Обновление страницы Премиума'):
            premium.goto(PREMIUM_URL)

        with allure.step('Проверка того, что премиум действительно не активен'):
            expect(premium.get_by_text('Оформление подписки')).to_be_visible()

# Необязательные задания
    @allure.title('Тест на расчет стоимости')
    @pytest.mark.parametrize('days',
                             [10, 29, 30, 31, 100, 179, 180, 181, 220, 364, 365, 366, 500],
                             ids=['10 дней', '29 дней', '30 дней', '31 день', '100 дней', '179 дней', '180 дней',
                                  '181 день', '220 дней', '364 дня', '365 дней', '366 дней', '500 дней'])
    def test_price(self, cancel_premium, premium, days):

        with allure.step('Ввод количества дней подписки'):
            premium.locator('[name="day"]').type(str(days))

        with allure.step('Ожидание, что кнопка "Перейти к оплате" доступна для клика'):
            expect(premium.get_by_role('button', name='Перейти к оплате')).to_be_enabled()

        if days < 30:
            expect_price = days * 100
        elif 30 <= days < 180:
            expect_price = days * 95
        elif 180 <= days < 365:
            expect_price = days * 90
        else:
            expect_price = days * 85

        with allure.step('Проверка расчета стоимости'):
            expect(premium.locator('.k_price_premium span')).to_have_text(f'{expect_price:,}'.replace(",", " "))


@allure.suite('Тесты на валидацию')
class TestCardValidation:
    @allure.title('Тест на валидацию номера карты')
    @pytest.mark.parametrize('value',
                             ['4111111111111', '4111111111111112'],
                             ids=['некорректная длина номера карты', 'номер карты не проходит по Луне'])
    def test_card_number_validation(self, cancel_premium, premium, value):

        with allure.step('Ввод количества дней подписки'):
            premium.locator('[name="day"]').fill('10')

        with allure.step('Клик по кнопке "Перейти к оплате"'):
            premium.get_by_role('button', name='Перейти к оплате').click()

        with allure.step('Заполнение данных карты'):
            premium.get_by_placeholder('0000 0000 0000 0000').fill(value)
            premium.get_by_placeholder('00/00').fill(card_data["details"]["card_actual"])
            premium.get_by_role('textbox', name='000', exact=True).fill(card_data["details"]["card_cvv"])
            premium.get_by_placeholder('GERMAN DOLNIKOV').type(card_data["details"]["card_name"])

        with allure.step('Проверка ошибки при вводе некорректного номера карты'):
            expect(premium.get_by_text('Неверный номер карты')).to_be_visible()
            expect(premium.get_by_role('button', name='Оплатить')).to_contain_class('disable')

    @allure.title('Тест на валидацию даты карты')
    @pytest.mark.parametrize('value',
                             ['01/36', '01/25'],
                             ids=['дата карты дальше 2035 года', 'дата карты в прошлом'])
    def test_card_date_validation(self, cancel_premium, premium, value):

        with allure.step('Ввод количества дней подписки'):
            premium.locator('[name="day"]').fill('10')

        with allure.step('Клик по кнопке "Перейти к оплате"'):
            premium.get_by_role('button', name='Перейти к оплате').click()

        with allure.step('Заполнение данных карты'):
            premium.get_by_placeholder('0000 0000 0000 0000').fill(card_data["details"]["card_number"])
            premium.get_by_placeholder('00/00').fill(value)
            premium.get_by_role('textbox', name='000', exact=True).fill(card_data["details"]["card_cvv"])
            premium.get_by_placeholder('GERMAN DOLNIKOV').type(card_data["details"]["card_name"])

        with allure.step('Проверка ошибки при вводе некорректной даты'):
            expect(premium.get_by_text('Неверный срок')).to_be_visible()
            expect(premium.get_by_role('button', name='Оплатить')).to_contain_class('disable')
