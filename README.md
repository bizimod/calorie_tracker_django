# 🥗 Дневник калорий

[![Django](https://img.shields.io/badge/Django-6.1.1-092E20?logo=django&logoColor=white)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/DRF-3.18.1-A30000)](https://www.django-rest-framework.org/)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![tests](https://github.com/bizimod/calorie_tracker_django/actions/workflows/tests.yml/badge.svg)](https://github.com/bizimod/calorie_tracker_django/actions/workflows/tests.yml)

Django-приложение для учёта питания: дневник по дням, расчёт КБЖУ, цели по калориям и макросам,
поиск продуктов и импорт из Open Food Facts.

![Дневник за день](docs/images/day.png)
![Статистика за месяц](docs/images/stats-month.png)

**Живое демо:** https://calorie-tracker-jn6r.onrender.com — `demo@example.com` / `demo12345`

> Бесплатный тариф Render засыпает после простоя — первое открытие может занять до минуты.

## ✨ Возможности

- Дневник по дням: завтрак, обед, ужин, перекус + навигация по датам
- Автоматический расчёт BMR и TDEE по анкете (вес, рост, возраст, пол, активность)
- Цели по калориям и БЖУ с поправкой на цель: похудение / поддержание / набор
- Сводка за день: съедено, цель, осталось, прогресс-бары по каждому макросу
- Поиск продукта и добавление в приём пищи в один клик, пересчёт на нужный вес
- Каталог продуктов и категорий, защита от дублей
- Импорт из Open Food Facts: по штрихкоду и поиском, с кэшем и лимитами
- Регистрация и вход: **JWT** для API, **сессии** для веб-интерфейса
- Обновление блока дня через **HTMX** — без перезагрузки страницы
- Права: каталог читают все, меняет только staff
- Админка для пользователей, продуктов и приёмов пищи
- 36 тестов: авторизация, профиль, дневник, продукты, веб-слой
- CI на GitHub Actions — тесты на каждый push

<details>
<summary>🖼️ Скриншоты (нажмите, чтобы развернуть)</summary>

**Дневник за день** — сводка, приёмы пищи, поиск продукта

![Дневник](docs/images/day.png)

**Профиль** — анкета и рассчитанные цели

![Профиль](docs/images/profile.png)

**Вход**

![Вход](docs/images/login.png)
</details>

## ⚙️ Используемые технологии

- Python 3.12+
- Django 6.1
- Django REST Framework + SimpleJWT
- django-filter, django-htmx
- SQLite (локально) / PostgreSQL (прод)
- gunicorn, whitenoise — прод-сервер и статика
- HTML, CSS (без фреймворков и сборки)
- requests — интеграция с Open Food Facts
- python-dotenv — конфигурация через `.env`
- GitHub Actions — CI

## 🧠 Как считается КБЖУ

1. **BMR** по формуле Миффлина — Сан Жеора:

   ```text
   мужчины: 10 × вес + 6.25 × рост − 5 × возраст + 5
   женщины: 10 × вес + 6.25 × рост − 5 × возраст − 161
   ```

2. **TDEE** = BMR × коэффициент активности (1.2 / 1.375 / 1.55 / 1.725 / 2.0).
3. **Калории** = TDEE × поправка на цель (0.8 похудение / 1.0 поддержание / 1.2 набор).
4. **Белки** = 2 г/кг, **жиры** = 0.9 г/кг, **углеводы** — остаток калорий (не ниже нуля).

Значения пересчитываются на лету и не хранятся, поэтому изменение веса сразу меняет цели.

## 🌳 Архитектура проекта

* `accounts` — пользователь с email-логином, профиль, сигнал создания профиля, JWT
* `products` — категории, продукты, интеграция с Open Food Facts
* `diary` — приёмы пищи и позиции, дневная сводка
* `web` — серверный интерфейс на шаблонах + HTMX
* `config` — настройки, URL, роутер API

```text
calorie_tracker_django/
├── .github/workflows/  # CI: тесты на каждый push
├── accounts/           # пользователь, профиль, авторизация
├── config/             # настройки Django, URL, API-роутер
├── diary/              # приёмы пищи, позиции, сводка
├── docs/images/        # скриншоты для README
├── products/           # каталог и Open Food Facts
├── static/css/         # стили
├── web/                # шаблоны, вьюхи, HTMX
├── build.sh            # команды сборки на Render
├── render.yaml         # инфраструктура Render: web-сервис + PostgreSQL
├── manage.py
├── .env.example
├── README.md
├── requirements.txt
└── requirements-dev.txt
```

## 🚀 Быстрый старт

```bash
git clone https://github.com/bizimod/calorie_tracker_django.git
cd calorie_tracker_django

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env               # и впиши свой DJANGO_SECRET_KEY
# для локальной разработки: DJANGO_DEBUG=True

python manage.py migrate
python manage.py seed_demo         # демо-данные и аккаунт demo@example.com
python manage.py runserver
```

Открыть <http://127.0.0.1:8000/> → войти как `demo@example.com` / `demo12345`.
Админка: <http://127.0.0.1:8000/admin/>.

Без `DJANGO_SECRET_KEY` проект намеренно не стартует — чтобы ключ не оказался в коде.

## 🔑 Переменные окружения

| Переменная | Обязательна | По умолчанию | Назначение |
|---|---|---|---|
| `DJANGO_SECRET_KEY` | да | — | секретный ключ Django |
| `DJANGO_DEBUG` | нет | `False` | режим отладки (`True` для локалки) |
| `DJANGO_ALLOWED_HOSTS` | нет | `localhost,127.0.0.1,::1` | разрешённые хосты через запятую |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | нет | — | доверенные домены для POST-форм (с `https://`) |
| `DATABASE_URL` | нет | `sqlite:///db.sqlite3` | строка подключения к БД; на проде — PostgreSQL |

## 🧪 Тесты

```bash
python manage.py test
```

```text
Ran 36 tests — OK
```

Тесты запускаются на каждый push через GitHub Actions — конфигурация в
`.github/workflows/tests.yml`, статус виден по бейджу вверху.

Что покрыто: регистрация и JWT, профиль и расчёт целей, приёмы пищи и пересчёт порций,
изоляция данных между пользователями, каталог и импорт из OFF, веб-слой и HTMX-обновления.

Линтеры и стабы для разработки:

```bash
pip install -r requirements-dev.txt
```

## ☁️ Деплой

Прод развёрнут на [Render](https://render.com): web-сервис + управляемый PostgreSQL.
Вся конфигурация описана в `render.yaml` — инфраструктура создаётся одним Blueprint-синком.

Во время сборки `build.sh` выполняет:

1. `pip install -r requirements.txt`
2. `python manage.py collectstatic --noinput`
3. `python manage.py migrate`
4. `python manage.py seed_demo`

Приложение запускается под gunicorn, статику раздаёт whitenoise.
Секретный ключ Render генерирует сам, `DATABASE_URL` подставляется из созданной базы.

## 🔌 API

Авторизация: `Authorization: Bearer <access>`.

| Метод | URL | Назначение | Доступ |
|---|---|---|---|
| `POST` | `/api/auth/register/` | регистрация | всем |
| `POST` | `/api/auth/token/` | получить access и refresh | всем |
| `POST` | `/api/auth/token/refresh/` | обновить access | всем |
| `POST` | `/api/auth/logout/` | отозвать refresh (blacklist) | JWT |
| `GET/PATCH/PUT` | `/api/profile/me/` | свой профиль и цели | JWT |
| `GET` | `/api/summary/?date=YYYY-MM-DD` | сводка за день | JWT |
| `GET/POST` | `/api/meals/` | приёмы пищи | JWT |
| `GET/POST` | `/api/meal-items/` | позиции приёма | JWT |
| `GET` | `/api/products/?search=` | каталог продуктов | JWT |
| `GET` | `/api/products/barcode/<code>/` | найти или импортировать по штрихкоду | JWT |
| `GET` | `/api/products/import-search/?q=` | поиск с импортом из OFF | JWT |
| `GET/POST/PATCH/DELETE` | `/api/category/` | категории | чтение — JWT, запись — staff |

Пример:

```bash
curl -X POST http://127.0.0.1:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"demo12345"}'

curl http://127.0.0.1:8000/api/summary/ \
  -H "Authorization: Bearer <access>"
```

## 🖥️ Веб-маршруты

| URL | Страница |
|---|---|
| `/` | дневник за сегодня |
| `/day/<YYYY-MM-DD>/` | конкретный день |
| `/products/search/` | поиск продуктов |
| `/profile/` | профиль и цели |
| `/accounts/login/`, `/register/` | вход и регистрация |
| `/admin/` | админка |

## 🗺️ Что дальше

- [x] PostgreSQL вместо SQLite
- [x] Деплой с публичной демо-ссылкой
- [x] CI на GitHub Actions
- [x] Статистика за неделю и месяц с графиками
- [ ] Редактирование веса существующей позиции (сейчас только удалить и добавить)
- [ ] Ввод штрихкода прямо в интерфейсе
