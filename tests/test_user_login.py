import allure
import requests

from urls import Urls
from messages import ErrorMessages

@allure.epic("Stellar Burgers API")
@allure.feature("Логин пользователя")
class TestUserLogin:
    
    @allure.title("Успешный логин существующего пользователя")
    def test_login_existing_user_returns_200_and_access_token(self, created_user):
        
        user_data, _ = created_user

        with allure.step("Отправляем POST /api/auth/login с валидными данными"):
            response = requests.post(
                Urls.BASE_URL + Urls.LOGIN,
                data={
                    "email": user_data["email"],
                    "password": user_data["password"],
                },
            )

        with allure.step("Проверяем код 200 и наличие accessToken"):
            assert response.status_code == 200, (
                f"Ожидался 200, получен {response.status_code}"
            )
            body = response.json()
            assert body["success"] is True
            assert body["accessToken"].startswith("Bearer ")

    @allure.title("Логин с неверным паролем возвращает 401")
    def test_login_with_wrong_password_returns_401(self, created_user):
        
        user_data, _ = created_user

        with allure.step("Отправляем POST /api/auth/login с неверным паролем"):
            response = requests.post(
                Urls.BASE_URL + Urls.LOGIN,
                data={
                    "email": user_data["email"],
                    "password": "definitely_wrong_password",
                },
            )

        with allure.step("Проверяем код 401 и сообщение об ошибке"):
            assert response.status_code == 401
            assert response.json()["success"] is False
            assert response.json()["message"] == ErrorMessages.INCORRECT_EMAIL_OR_PASSWORD

    @allure.title("Логин с несуществующим email возвращает 401")
    def test_login_with_nonexistent_email_returns_401(self):
       
        with allure.step("Отправляем POST /api/auth/login с несуществующим email"):
            response = requests.post(
                Urls.BASE_URL + Urls.LOGIN,
                data={
                    "email": "nobody_with_this_email_exists_12345@yandex.ru",
                    "password": "any_password",
                },
            )

        with allure.step("Проверяем код 401 и сообщение об ошибке"):
            assert response.status_code == 401
            assert response.json()["success"] is False
            assert response.json()["message"] == ErrorMessages.INCORRECT_EMAIL_OR_PASSWORD