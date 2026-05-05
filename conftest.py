import allure
import pytest
import requests

from urls import Urls
from helpers import generate_user_data


# Генерирует уникальные данные пользователя для теста
@pytest.fixture
def user_data():
    return generate_user_data()


# Регистрирует тестового пользователя и автоматически удаляет его после теста
@pytest.fixture
def created_user(user_data):
    with allure.step("Регистрация тестового пользователя"):
        response = requests.post(
            Urls.BASE_URL + Urls.REGISTER,
            data=user_data,
        )
        if response.status_code != 200:
            raise RuntimeError(
                f"Не удалось зарегистрировать пользователя в фикстуре: "
                f"{response.status_code} {response.text}"
            )
        access_token = response.json()["accessToken"]

    yield user_data, access_token

    with allure.step("Удаление тестового пользователя"):
        requests.delete(
            Urls.BASE_URL + Urls.USER,
            headers={"Authorization": access_token},
        )


# Teardown: удаляет пользователей, созданных внутри теста, по переданным токенам
@pytest.fixture
def cleanup_created_user():
    tokens_to_cleanup = []

    def register_token(access_token):
        if access_token:
            tokens_to_cleanup.append(access_token)

    yield register_token

    for token in tokens_to_cleanup:
        with allure.step("Удаление пользователя, созданного в тесте"):
            requests.delete(
                Urls.BASE_URL + Urls.USER,
                headers={"Authorization": token},
            )


# Получает актуальные хеши ингредиентов из API
@pytest.fixture(scope="session")
def ingredient_hashes():
    with allure.step("Получаем список актуальных ингредиентов"):
        response = requests.get(Urls.BASE_URL + Urls.INGREDIENTS)
        if response.status_code != 200:
            raise RuntimeError(
                f"Не удалось получить ингредиенты: {response.status_code}"
            )
        all_ingredients = response.json()["data"]
        if len(all_ingredients) < 2:
            raise RuntimeError("В API должно быть хотя бы 2 ингредиента")

    return {
        "valid": [all_ingredients[0]["_id"], all_ingredients[1]["_id"]],
        "invalid": "invalid_hash_xxxxxxxxxxxxxxxxxx",
    }