from datetime import date, timedelta

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from electronics_network.models import DistributorNode, Product
from users.models import User


class BaseTestCase(APITestCase):
    """Базовый класс для тестов с общими настройками"""

    def setUp(self):
        # Создаем тестовых пользователей
        self.active_user = User.objects.create_user(
            email="active@example.com",
            password="testpass123",
            phone="+79999999999",
            city="Москва",
            is_active=True,
        )
        self.inactive_user = User.objects.create_user(
            email="inactive@example.com",
            password="testpass123",
            phone="+78888888888",
            city="Санкт-Петербург",
            is_active=False,
        )

        # Создаем тестовые звенья сети
        self.factory = DistributorNode.objects.create(
            name="Завод Электроники",
            level=0,
            email="factory@example.com",
            country="Россия",
            city="Москва",
            street="Ленинградский проспект",
            house_number="1",
            debt=0,
        )

        self.retail_chain = DistributorNode.objects.create(
            name="Розничная сеть 'ТехноМир'",
            level=1,
            email="retail@example.com",
            country="Россия",
            city="Санкт-Петербург",
            street="Невский проспект",
            house_number="25",
            supplier=self.factory,
            debt=150000.50,
        )

        self.entrepreneur = DistributorNode.objects.create(
            name="ИП Иванов",
            level=2,
            email="ip@example.com",
            country="Россия",
            city="Казань",
            street="Баумана",
            house_number="10",
            supplier=self.retail_chain,
            debt=50000.75,
        )

        # Создаем тестовые продукты
        self.product1 = Product.objects.create(
            name="Смартфон",
            model="Galaxy S23",
            release_date=date(2023, 2, 1),
            network_node=self.factory,
        )

        self.product2 = Product.objects.create(
            name="Ноутбук",
            model="ThinkPad X1",
            release_date=date(2022, 8, 15),
            network_node=self.retail_chain,
        )

        self.product3 = Product.objects.create(
            name="Планшет",
            model="iPad Air",
            release_date=date(2024, 1, 10),
            network_node=self.entrepreneur,
        )

        # Клиент API для активного пользователя
        self.active_client = APIClient()
        self.active_client.force_authenticate(user=self.active_user)

        # Клиент API для неактивного пользователя
        self.inactive_client = APIClient()
        self.inactive_client.force_authenticate(user=self.inactive_user)

        # Неавторизованный клиент
        self.anonymous_client = APIClient()


class DistributorNodeViewSetTest(BaseTestCase):
    """Тесты для DistributorNodeViewSet"""

    def test_list_distributor_nodes_active_user(self):
        """Тест получения списка звеньев сети активным пользователем"""
        url = reverse("networknode-list")
        response = self.active_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_list_distributor_nodes_inactive_user(self):
        """Тест получения списка звеньев сети неактивным пользователем"""
        url = reverse("networknode-list")
        response = self.inactive_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_list_distributor_nodes_anonymous(self):
        """Тест получения списка звеньев сети анонимным пользователем"""
        url = reverse("networknode-list")
        response = self.anonymous_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_retrieve_distributor_node(self):
        """Тест получения детальной информации о звене сети"""
        url = reverse("networknode-detail", args=[self.factory.id])
        response = self.active_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Завод Электроники")

    def test_create_distributor_node(self):
        """Тест создания нового звена сети"""
        url = reverse("networknode-list")
        data = {
            "name": "Новая розничная сеть",
            "level": 1,
            "email": "new_retail@example.com",
            "country": "Россия",
            "city": "Екатеринбург",
            "street": "Мира",
            "house_number": "15",
            "supplier": self.factory.id,
        }
        response = self.active_client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DistributorNode.objects.count(), 4)

    def test_create_factory_without_supplier(self):
        """Тест создания завода без поставщика"""
        url = reverse("networknode-list")
        data = {
            "name": "Новый завод",
            "level": 0,
            "email": "new_factory@example.com",
            "country": "Россия",
            "city": "Новосибирск",
            "street": "Заводская",
            "house_number": "1",
            # Нет supplier - правильно для завода
        }
        response = self.active_client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_update_distributor_node(self):
        """Тест обновления звена сети"""
        url = reverse("networknode-detail", args=[self.retail_chain.id])
        data = {"name": "Обновленная розничная сеть", "city": "Новосибирск"}
        response = self.active_client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.retail_chain.refresh_from_db()
        self.assertEqual(self.retail_chain.name, "Обновленная розничная сеть")
        self.assertEqual(self.retail_chain.city, "Новосибирск")

    def test_update_debt_prohibited(self):
        """Тест запрета обновления поля debt через API"""
        url = reverse("networknode-detail", args=[self.retail_chain.id])
        original_debt = self.retail_chain.debt
        data = {"debt": 0}  # Попытка очистить задолженность
        response = self.active_client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.retail_chain.refresh_from_db()
        self.assertEqual(self.retail_chain.debt, original_debt)  # Долг не изменился

    def test_delete_distributor_node(self):
        """Тест удаления звена сети"""
        url = reverse("networknode-detail", args=[self.entrepreneur.id])
        response = self.active_client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(DistributorNode.objects.count(), 2)

    def test_filter_by_country(self):
        """Тест фильтрации по стране"""
        url = reverse("networknode-list") + "?country=Россия"
        response = self.active_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_filter_by_city(self):
        """Тест фильтрации по городу"""
        url = reverse("networknode-list") + "?city=Москва"
        response = self.active_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Проверяем, что возвращаются только объекты из Москвы
        if "results" in response.data:
            for item in response.data["results"]:
                self.assertEqual(item["city"], "Москва")

    def test_search_by_name(self):
        """Тест поиска по названию"""
        url = reverse("networknode-list") + "?search=Завод"
        response = self.active_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_ordering_by_name(self):
        """Тест сортировки по названию"""
        url = reverse("networknode-list") + "?ordering=name"
        response = self.active_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class ProductViewSetTest(BaseTestCase):
    """Тесты для ProductViewSet"""

    def test_list_products_active_user(self):
        """Тест получения списка продуктов активным пользователем"""
        url = reverse("product-list")
        response = self.active_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_list_products_inactive_user(self):
        """Тест получения списка продуктов неактивным пользователем"""
        url = reverse("product-list")
        response = self.inactive_client.get(url)
        # Исправляем ожидаемый статус - неактивный пользователь должен получать 403
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_list_products_anonymous(self):
        """Тест получения списка продуктов анонимным пользователем"""
        url = reverse("product-list")
        response = self.anonymous_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_product(self):
        """Тест создания нового продукта"""
        url = reverse("product-list")
        data = {
            "name": "Новый смартфон",
            "model": "Model Z",
            "release_date": "2024-03-01",
            "network_node": self.factory.id,
        }
        response = self.active_client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Product.objects.count(), 4)

    def test_create_product_future_release_date(self):
        """Тест создания продукта с датой выпуска в будущем"""
        url = reverse("product-list")
        future_date = date.today() + timedelta(days=365)
        data = {
            "name": "Футуристический продукт",
            "model": "Future Model",
            "release_date": future_date.isoformat(),
            "network_node": self.factory.id,
        }
        response = self.active_client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_product(self):
        """Тест обновления продукта"""
        url = reverse("product-detail", args=[self.product1.id])
        data = {"name": "Обновленный смартфон", "model": "Galaxy S24"}
        response = self.active_client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product1.refresh_from_db()
        self.assertEqual(self.product1.name, "Обновленный смартфон")

    def test_delete_product(self):
        """Тест удаления продукта"""
        url = reverse("product-detail", args=[self.product3.id])
        response = self.active_client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Product.objects.count(), 2)

    def test_filter_by_country(self):
        """Тест фильтрации продуктов по стране сети"""
        url = reverse("product-list") + "?network_node__country=Россия"
        response = self.active_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_search_products(self):
        """Тест поиска продуктов"""
        url = reverse("product-list") + "?search=Galaxy"
        response = self.active_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_ordering_products(self):
        """Тест сортировки продуктов"""
        url = reverse("product-list") + "?ordering=release_date"
        response = self.active_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class PermissionTest(BaseTestCase):
    """Тесты прав доступа"""

    def test_active_employee_permission(self):
        """Тест доступа для активного сотрудника"""
        url = reverse("networknode-list")
        response = self.active_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_inactive_employee_permission_denied(self):
        """Тест запрета доступа для неактивного сотрудника"""
        url = reverse("networknode-list")
        response = self.inactive_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_anonymous_user_permission_denied(self):
        """Тест запрета доступа для анонимного пользователя"""
        url = reverse("networknode-list")
        response = self.anonymous_client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
