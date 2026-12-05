# Flask Ads API

REST API для сайта объявлений на Flask.

## Установка и запуск
1. Создайте виртуальное окружение: `python -m venv venv`
2. Активируйте его: `venv\Scripts\activate` (Windows)
3. Установите зависимости: `pip install Flask Flask-SQLAlchemy Flask-HTTPAuth Werkzeug`
4. Запустите сервер: `python app.py`

## Эндпоинты
- `POST /register` — регистрация пользователя
- `POST /ads` — создание объявления (требует авторизации)
- `GET /ads/<id>` — получение объявления
- `PUT /ads/<id>` — редактирование (только владелец)
- `DELETE /ads/<id>` — удаление (только владелец)
