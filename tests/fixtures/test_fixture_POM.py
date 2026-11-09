import os

import allure
import pytest
import requests


from pages.login_page import LoginPage
from pages.main_page import MainPage
from pages.premium_page import PremiumPage
from pages.trainer_page import TrainerPage
from tests.data.card import card_data
from tests.helpers.api_helpers import ApiSession


@pytest.fixture(scope='session')
def api_session():

    with allure.step('Создание сессии'):
        with requests.Session() as session:
            with allure.step('Настройка токена авторизации'):
                session.headers.update({'trainer_token': os.getenv('POKEMONBATTLE_TOKEN')})

                yield ApiSession(session)


@pytest.fixture
def login(page):
    with allure.step('Переход на страницу авторизации'):
        login_page = LoginPage(page)
        login_page.open('https://pokemonbattle.ru/')

    with allure.step('Проверка перехода на страницу авторизации'):
        login_page.should_be_login_page()

    with allure.step('Ввод данных аккаунта + клик по кнопке "Войти"'):
        login_page.login()

    with allure.step('Проверка перехода на главную страницу после авторизации'):
        main_page = MainPage(page)
        main_page.should_be_main_page()
        main_page.should_be_visible(main_page.trainer_badge)

    yield page


@pytest.fixture
def trainer(login):
    main_page = MainPage(login)
    trainer_page = TrainerPage(login)

    with allure.step('Клик по логотипу тренера'):
        main_page.go_to_trainer_page()

    with allure.step('Проверка открытия страницы тренера'):
        trainer_page.should_be_trainer_page()

    with allure.step('Проверка наличия атрибута страницы тренера'):
        trainer_page.should_be_visible(trainer_page.trainer_name)

    yield trainer_page


@pytest.fixture
def premium(trainer):

    premium_page = PremiumPage(trainer.page)
    trainer_page = TrainerPage(trainer.page)

    with allure.step('Клик по кнопке Премиума'):
        trainer_page.go_to_premium_page()

    with allure.step('Проверка открытия страницы премиума'):
        premium_page.should_be_premium_page()

    yield premium_page


@pytest.fixture()
def cancel_premium(api_session):

    with allure.step('Отправка POST-запроса на отмену premium-подписки'):
        api_session.post(
            'https://lavka.pokemonbattle.ru/' + 'cancel_premium')

    yield

    with allure.step('Отправка POST-запроса на отмену premium-подписки'):
        api_session.post(
            'https://lavka.pokemonbattle.ru/' + 'cancel_premium')


@pytest.fixture()
def buy_premium(api_session):
    with allure.step('Отправка POST-запроса на оформление подписки'):
        api_session.post(
            'https://lavka.pokemonbattle.ru/' + 'payments',
            json=card_data
        )

    yield

    with allure.step('Отправка POST-запроса на оформление подписки'):
        api_session.post(
            'https://lavka.pokemonbattle.ru/' + 'payments',
            json=card_data
        )
