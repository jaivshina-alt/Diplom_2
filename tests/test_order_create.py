import allure
import requests

from urls import Urls
from messages import ErrorMessages


@allure.epic("Stellar Burgers API")
@allure.feature("Создание заказа")
class TestOrderCreate:

    @allure.title("Создание заказа с авторизацией возвращает 200")
    def test_create_order_authorized_with_ingredients_returns_200(
        self, created_user, ingredient_hashes
    ):

        _, access_token = created_user

        with allure.step("Создаем заказ с токеном авторизации"):
            response = requests.post(
                Urls.BASE_URL + Urls.ORDERS,
                headers={"Authorization": access_token},
                data={"ingredients": ingredient_hashes["valid"]},
            )

        with allure.step("Проверяем 200, success=True и наличие номера заказа"):
            assert response.status_code == 200
            body = response.json()
            assert body["success"] is True
            assert body["order"]["number"] > 0

    @allure.title("Создание заказа без авторизации с ингредиентами возвращает 200")
    def test_create_order_unauthorized_with_ingredients_returns_200(
        self, ingredient_hashes
    ):
       
        with allure.step("Создаем заказ без токена авторизации"):
            response = requests.post(
                Urls.BASE_URL + Urls.ORDERS,
                data={"ingredients": ingredient_hashes["valid"]},
            )

        with allure.step("Проверяем 200 и success=True"):
            assert response.status_code == 200
            assert response.json()["success"] is True

    @allure.title("Создание заказа без ингредиентов возвращает 400")
    def test_create_order_without_ingredients_returns_400(self, created_user):
        
        _, access_token = created_user

        with allure.step("Создаем заказ с пустым списком ингредиентов"):
            response = requests.post(
                Urls.BASE_URL + Urls.ORDERS,
                headers={"Authorization": access_token},
                data={"ingredients": []},
            )

        with allure.step("Проверяем код 400 и success=False"):
            assert response.status_code == 400
            assert response.json()["success"] is False

    @allure.title("Создание заказа с невалидным хешем ингредиента возвращает 500")
    def test_create_order_with_invalid_ingredient_hash_returns_500(
        self, created_user, ingredient_hashes
    ):
        
        _, access_token = created_user

        with allure.step("Создаем заказ с битым хешем ингредиента"):
            response = requests.post(
                Urls.BASE_URL + Urls.ORDERS,
                headers={"Authorization": access_token},
                data={"ingredients": [ingredient_hashes["invalid"]]},
            )

        with allure.step("Проверяем код 500"):
            assert response.status_code == 500

    @allure.title("Создание заказа без ингредиентов и без авторизации возвращает 400")
    def test_create_order_unauthorized_without_ingredients_returns_400(self):
        
        with allure.step("Создаем заказ без токена и с пустым списком ингредиентов"):
            response = requests.post(
                Urls.BASE_URL + Urls.ORDERS,
                data={"ingredients": []},
            )

        with allure.step("Проверяем код 400 и success=False"):
            assert response.status_code == 400
            assert response.json()["success"] is False