import os

import allure
import pytest
import requests

from playwright.sync_api import expect

from tests.config.urls import BASE_URL
from tests.data.card import card_data
from tests.data.constants import my_trainer_id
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
        page.goto(BASE_URL)

    with allure.step('Ввод данных аккаунта'):
        page.get_by_role('textbox', name='Почта').fill(os.getenv("LOGIN"))
        page.get_by_role('textbox', name='Пароль').fill(os.getenv("PASSWORD"))

    with allure.step('Клик по кнопке войти'):
        page.get_by_role('button', name='Войти').click()

    with allure.step('Проверка перехода на главную страницу после авторизации'):
        expect(page).to_have_url(BASE_URL)
        expect(page.get_by_role('link', name='ID ' + my_trainer_id + ' логотип')).to_be_visible()

    yield page


@pytest.fixture
def premium(login):
    with allure.step('Клик по логотипу тренера'):
        login.get_by_role('link', name='ID ' + my_trainer_id + ' логотип').click()

    with allure.step('Клик по кнопке Премиума'):
        login.locator("[data-qa='premium']").click()

    with allure.step('Проверка открытия страницы премиума'):
        expect(login).to_have_url(BASE_URL + 'premium')

    yield login


@pytest.fixture()
def cancel_premium(api_session):

    with allure.step('Отправка POST-запроса на отмену premium-подписки'):
        response = api_session.post(
            'https://lavka.pokemonbattle.ru/' + 'cancel_premium')

    yield

    with allure.step('Отправка POST-запроса на отмену premium-подписки'):
        response = api_session.post(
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
