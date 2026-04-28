import allure
import pytest
import requests

from urls import Urls
from helpers import generate_user_data


# Генерирует уникальные данные пользователя для теста
@pytest.fixture
def user_data():
  
    return generate_user_data()


# Регистрирует пользователя и автоматически удаляет его после теста 
@pytest.fixture
def created_user(user_data):
   
    with allure.step("Регистрация тестового пользователя"):
        response = requests.post(
            Urls.BASE_URL + Urls.REGISTER,
            data=user_data,
        )
        assert response.status_code == 200, (
            f"Не удалось зарегистрировать пользователя: "
            f"{response.status_code} {response.text}"
        )
        access_token = response.json()["accessToken"]

    yield user_data, access_token

    with allure.step("Удаление тестового пользователя"):
        requests.delete(
            Urls.BASE_URL + Urls.USER,
            headers={"Authorization": access_token},
        )


# Получает актуальные хеши ингредиентов 
@pytest.fixture(scope="session")
def ingredient_hashes():
   
    with allure.step("Получаем список актуальных ингредиентов"):
        response = requests.get(Urls.BASE_URL + Urls.INGREDIENTS)
        assert response.status_code == 200, (
            f"Не удалось получить ингредиенты: {response.status_code}"
        )
        all_ingredients = response.json()["data"]
        assert len(all_ingredients) >= 2, "В API должно быть хотя бы 2 ингредиента"

    return {
        "valid": [all_ingredients[0]["_id"], all_ingredients[1]["_id"]],
        "invalid": "invalid_hash_xxxxxxxxxxxxxxxxxx",
    }