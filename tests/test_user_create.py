import allure
import pytest
import requests

from urls import Urls
from messages import ErrorMessages
from helpers import generate_user_data


@allure.epic("Stellar Burgers API")
@allure.feature("Создание пользователя")
class TestUserCreate:
    
    @allure.title("Успешная регистрация уникального пользователя")
    def test_create_unique_user_returns_200_and_access_token(self, created_user):
        
        user_data, access_token = created_user

        with allure.step("Проверяем, что accessToken получен и не пустой"):
            assert access_token, "accessToken должен быть непустой строкой"
            assert access_token.startswith("Bearer "), (
                "accessToken должен начинаться с 'Bearer '"
            )

    @allure.title("Регистрация уже существующего пользователя возвращает 403")
    def test_create_duplicate_user_returns_403(self, created_user):
       
        user_data, _ = created_user

        with allure.step("Повторная регистрация с теми же данными"):
            response = requests.post(
                Urls.BASE_URL + Urls.REGISTER,
                data=user_data,
            )

        with allure.step("Проверяем код ответа и сообщение об ошибке"):
            assert response.status_code == 403, (
                f"Ожидался 403, получен {response.status_code}"
            )
            assert response.json()["success"] is False
            assert response.json()["message"] == ErrorMessages.USER_ALREADY_EXISTS

    @allure.title("Регистрация без обязательного поля {missing_field} возвращает 403")
    @pytest.mark.parametrize("missing_field", ["email", "password", "name"])
    def test_create_user_without_required_field_returns_403(self, missing_field):
        
        user_data = generate_user_data()
        del user_data[missing_field]

        with allure.step(f"Отправляем запрос без поля '{missing_field}'"):
            response = requests.post(
                Urls.BASE_URL + Urls.REGISTER,
                data=user_data,
            )

        with allure.step("Проверяем код ответа и сообщение об ошибке"):
            assert response.status_code == 403
            assert response.json()["success"] is False
            assert response.json()["message"] == ErrorMessages.REQUIRED_FIELDS_MISSING