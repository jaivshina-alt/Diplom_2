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
    def test_create_unique_user_returns_200_and_access_token(
        self, user_data, cleanup_created_user
    ):
        with allure.step("Отправляем POST /api/auth/register с уникальными данными"):
            response = requests.post(
                Urls.BASE_URL + Urls.REGISTER,
                data=user_data,
            )

        with allure.step("Проверяем код 200 и accessToken"):
            assert response.status_code == 200, (
                f"Ожидался 200, получен {response.status_code}"
            )
            body = response.json()
            assert body["success"] is True
            access_token = body["accessToken"]
            assert access_token, "accessToken должен быть непустой строкой"
            assert access_token.startswith("Bearer "), (
                "accessToken должен начинаться с 'Bearer '"
            )

        # Регистрируем токен на удаление в teardown
        cleanup_created_user(access_token)

    @allure.title("Регистрация уже существующего пользователя возвращает 403")
    def test_create_duplicate_user_returns_403(
        self, user_data, cleanup_created_user
    ):
        with allure.step("Подготовка: регистрируем пользователя в первый раз"):
            first_response = requests.post(
                Urls.BASE_URL + Urls.REGISTER,
                data=user_data,
            )
            if first_response.status_code != 200:
                raise RuntimeError(
                    "Не удалось создать пользователя для проверки дубликата: "
                    f"{first_response.status_code} {first_response.text}"
                )
            cleanup_created_user(first_response.json()["accessToken"])

        with allure.step("Повторно отправляем тот же запрос регистрации"):
            response = requests.post(
                Urls.BASE_URL + Urls.REGISTER,
                data=user_data,
            )

        with allure.step("Проверяем код 403 и сообщение об ошибке"):
            assert response.status_code == 403, (
                f"Ожидался 403, получен {response.status_code}"
            )
            body = response.json()
            assert body["success"] is False
            assert body["message"] == ErrorMessages.USER_ALREADY_EXISTS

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

        with allure.step("Проверяем код 403 и сообщение об ошибке"):
            assert response.status_code == 403
            body = response.json()
            assert body["success"] is False
            assert body["message"] == ErrorMessages.REQUIRED_FIELDS_MISSING
