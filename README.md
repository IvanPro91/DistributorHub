# Электронная Торговая Сеть (DistributorHub)

Веб-приложение для управления иерархической сетью по продаже электроники с API-интерфейсом и админ-панелью.

## Стек технологий

- Python 3.8+
- Django 3.2+
- Django REST Framework 3.10+
- PostgreSQL 10+

## Установка и запуск

### 1. Клонирование репозитория

#bash
git clone <repository-url>
cd DistributorHub
#

### 2. Создание виртуального окружения

#bash
python -m venv venv
#

### 3. Активация виртуального окружения

**Linux/MacOS:**
#bash
source venv/bin/activate
#

**Windows:**
#bash
venv\Scripts\activate
#

### 4. Установка зависимостей

#bash
pip install -r requirements.txt
#

### 5. Настройка базы данных

Создайте файл `.env` в корне проекта:

#env
DEBUG=True
SECRET_KEY=your-secret-key-here
DB_NAME=electronics_network
DB_USER=your-db-username
DB_PASSWORD=your-db-password
DB_HOST=localhost
DB_PORT=5432
#

### 6. Применение миграций

#bash
python manage.py migrate
#

### 7. Создание суперпользователя

#bash
python manage.py createsuperuser
#

### 8. Запуск сервера

#bash
python manage.py runserver
#

Приложение будет доступно по адресу: http://localhost:8000

## API Endpoints

### Аутентификация
- `POST /api/auth/login/` - Вход
- `POST /api/auth/logout/` - Выход

### Звенья сети
- `GET /api/network-nodes/` - Список всех звеньев
- `POST /api/network-nodes/` - Создание нового звена
- `GET /api/network-nodes/{id}/` - Детальная информация
- `PUT /api/network-nodes/{id}/` - Полное обновление
- `PATCH /api/network-nodes/{id}/` - Частичное обновление
- `DELETE /api/network-nodes/{id}/` - Удаление

### Продукты
- `GET /api/products/` - Список всех продуктов
- `POST /api/products/` - Создание нового продукта
- `GET /api/products/{id}/` - Детальная информация
- `PUT /api/products/{id}/` - Полное обновление
- `PATCH /api/products/{id}/` - Частичное обновление
- `DELETE /api/products/{id}/` - Удаление

## Фильтрация и поиск

### Для звеньев сети:
- `GET /api/network-nodes/?country=Россия`
- `GET /api/network-nodes/?city=Москва`
- `GET /api/network-nodes/?level=1`
- `GET /api/network-nodes/?search=Завод`
- `GET /api/network-nodes/?ordering=name`

### Для продуктов:
- `GET /api/products/?network_node__country=Россия`
- `GET /api/products/?network_node__city=Москва`
- `GET /api/products/?search=iPhone`
- `GET /api/products/?ordering=release_date`

## Админ-панель

Админ-панель доступна по адресу: `/admin/`

Особенности:
- Ссылка на поставщика на странице объекта
- Фильтр по городу в списке объектов
- Admin action для очистки задолженности
- Отображение иерархии сети

## Тестирование

Запуск тестов:

#bash
python manage.py test
#

Запуск с подробным выводом:

#bash
python manage.py test -v 2
#

## Модели данных

### DistributorNode (Звено сети)
- **Уровни**: 0-Завод, 1-Розничная сеть, 2-ИП
- **Контакты**: email, страна, город, улица, номер дома
- **Финансы**: задолженность перед поставщиком
- **Иерархия**: ссылка на поставщика

### Product (Продукт)
- Название, модель, дата выхода на рынок
- Связь с звеном сети

## Бизнес-правила

1. **Иерархия**: Завод → Розничная сеть → ИП
2. **Поставщики**: Завод не может иметь поставщика
3. **Задолженность**: Запрещено обновление через API
4. **Доступ**: Только активные сотрудники имеют доступ к API

## Разработка

Структура проекта: