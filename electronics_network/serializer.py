from datetime import date, timedelta

from rest_framework import serializers

from electronics_network.models import DistributorNode, Product


class DistributorNodeShortSerializer(serializers.ModelSerializer):
    """Укороченный сериализатор для звена сети"""

    level_display = serializers.CharField(source="get_level_display", read_only=True)
    full_address = serializers.SerializerMethodField()
    contact_info = serializers.SerializerMethodField()
    products_count = serializers.SerializerMethodField()

    class Meta:
        model = DistributorNode
        fields = [
            "id",
            "name",
            "level",
            "level_display",
            "email",
            "country",
            "city",
            "full_address",
            "contact_info",
            "products_count",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_full_address(self, obj):
        """Возвращает полный адрес в читаемом формате"""
        return f"{obj.country}, {obj.city}, {obj.street}, д. {obj.house_number}"

    def get_contact_info(self, obj):
        """Возвращает основную контактную информацию"""
        return f"{obj.email} | {obj.city}, {obj.country}"

    def get_products_count(self, obj):
        """Возвращает количество продуктов у звена сети"""
        return obj.products.count()


class DistributorNodeSupplierSerializer(serializers.ModelSerializer):
    """Сериализатор для отображения информации о поставщике"""

    level_display = serializers.CharField(source="get_level_display", read_only=True)
    location = serializers.SerializerMethodField()

    class Meta:
        model = DistributorNode
        fields = [
            "id",
            "name",
            "level",
            "level_display",
            "email",
            "location",
            "city",
            "country",
        ]

    def get_location(self, obj):
        """Возвращает локацию поставщика"""
        return f"{obj.city}, {obj.country}"


class DistributorNodeListSerializer(serializers.ModelSerializer):
    """Сериализатор для списка звеньев сети"""

    level_display = serializers.CharField(source="get_level_display", read_only=True)
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    supplier_level = serializers.CharField(
        source="supplier.get_level_display", read_only=True, allow_null=True
    )
    products_count = serializers.SerializerMethodField()
    has_debt = serializers.SerializerMethodField()

    class Meta:
        model = DistributorNode
        fields = [
            "id",
            "name",
            "level_display",
            "email",
            "city",
            "country",
            "supplier_name",
            "supplier_level",
            "products_count",
            "debt",
            "has_debt",
            "created_at",
        ]

    def get_products_count(self, obj):
        """Количество продуктов"""
        return obj.products.count()

    def get_has_debt(self, obj):
        """Флаг наличия задолженности"""
        return obj.debt > 0


class DistributorNodeCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания звена сети"""

    class Meta:
        model = DistributorNode
        fields = [
            "name",
            "level",
            "email",
            "country",
            "city",
            "street",
            "house_number",
            "supplier",
        ]

    def validate(self, data):
        """Валидация данных при создании"""
        level = data.get("level")
        supplier = data.get("supplier")

        # Завод не может иметь поставщика
        if level == 0 and supplier:
            raise serializers.ValidationError(
                {"supplier": "Завод не может иметь поставщика"}
            )

        if level in [1, 2] and not supplier:
            raise serializers.ValidationError(
                {"supplier": "Розничная сеть и ИП должны иметь поставщика"}
            )

        if supplier:
            current = supplier
            while current:
                if current == data.get("instance"):
                    raise serializers.ValidationError(
                        {
                            "supplier": "Обнаружена циклическая зависимость в цепочке поставщиков"
                        }
                    )
                current = current.supplier

        return data


class ProductSerializer(serializers.ModelSerializer):
    """Сериализатор для чтения продуктов"""

    network_node = DistributorNodeShortSerializer(read_only=True)
    is_recent = serializers.SerializerMethodField()
    age_days = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "model",
            "release_date",
            "network_node",
            "is_recent",
            "age_days",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_is_recent(self, obj):
        """Проверяет, является ли продукт недавно выпущенным (менее года)"""
        one_year_ago = date.today() - timedelta(days=365)
        return obj.release_date >= one_year_ago

    def get_age_days(self, obj):
        """Возвращает возраст продукта в днях"""
        return (date.today() - obj.release_date).days


class DistributorNodeSerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True, read_only=True)

    class Meta:
        model = DistributorNode
        fields = "__all__"
        read_only_fields = ["debt"]


class DistributorNodeDetailSerializer(serializers.ModelSerializer):
    """Сериализатор для детального просмотра звена сети"""

    level_display = serializers.CharField(source="get_level_display", read_only=True)
    supplier_info = DistributorNodeSupplierSerializer(source="supplier", read_only=True)
    products = ProductSerializer(many=True, read_only=True)
    full_address = serializers.SerializerMethodField()
    hierarchy_path = serializers.SerializerMethodField()

    class Meta:
        model = DistributorNode
        fields = [
            "id",
            "name",
            "level",
            "level_display",
            "email",
            "country",
            "city",
            "street",
            "house_number",
            "full_address",
            "supplier",
            "supplier_info",
            "debt",
            "products",
            "hierarchy_path",
            "created_at",
        ]
        read_only_fields = ["debt", "created_at"]

    def get_full_address(self, obj):
        """Полный адрес"""
        return f"{obj.country}, {obj.city}, {obj.street}, д. {obj.house_number}"

    def get_hierarchy_path(self, obj):
        """Путь в иерархии сети"""
        path = []
        current = obj
        while current:
            path.insert(
                0,
                {
                    "id": current.id,
                    "name": current.name,
                    "level": current.get_level_display(),
                },
            )
            current = current.supplier
        return path


class ProductCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания и обновления продуктов"""

    class Meta:
        model = Product
        fields = ["id", "name", "model", "release_date", "network_node"]

    def validate_network_node(self, value):
        """Валидация звена сети"""
        if not value:
            raise serializers.ValidationError("Network node is required")
        return value

    def validate_release_date(self, value):
        """Валидация даты выпуска"""
        if value > date.today():
            raise serializers.ValidationError("Release date cannot be in the future")
        return value

    def validate(self, data):
        """Дополнительная валидация"""
        # Можно добавить проверки на уникальность продукта в сети и т.д.
        return data
