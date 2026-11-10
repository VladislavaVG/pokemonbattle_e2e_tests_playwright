import subprocess

pytest_plugins = ['tests.fixtures.ui_system_fixtures', 'tests.fixtures.test_fixture_POM']


def pytest_addoption(parser):
    parser.addoption(
        '--html-report',
        action='store_true',
        default=False,
        help='Сгенерировать отчет в формате HTML в директорию allure report'
    )

# Писать хуки нужно здесь. Хуки - функции, которые выполняются на определенных этапах. Данный хук выполнится, когда закончится
# вся тестовая сессия.
# Здесь "session" это сессия самого pytest
# subprocess отвечает за запуск команд операционной системы


def pytest_sessionfinish(session):
    if session.config.getoption('--html-report'):
        subprocess.call(['allure', 'generate', '--clean', '--single-file', 'allure-results'])
