# Project Folder Structure

```text
Fin_back/
├── .env
├── .env.example
├── db.sqlite3
├── manage.py
├── README.md
├── requirements.txt
├── config/
│   ├── api_urls.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── __init__.py
├── dashboard/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── views.py
│   ├── __init__.py
│   ├── migrations/
│   │   └── __init__.py
│   ├── permissions/
│   │   └── __init__.py
│   ├── serializers/
│   │   ├── dashboard_serializers.py
│   │   └── __init__.py
│   ├── services/
│   │   ├── summary_service.py
│   │   └── __init__.py
│   ├── urls/
│   │   ├── dashboard_urls.py
│   │   └── __init__.py
│   └── views/
│       ├── dashboard_views.py
│       └── __init__.py
├── finance/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── views.py
│   ├── __init__.py
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   ├── 0002_initial.py
│   │   └── __init__.py
│   ├── permissions/
│   │   └── __init__.py
│   ├── serializers/
│   │   ├── record_serializers.py
│   │   └── __init__.py
│   ├── services/
│   │   ├── record_service.py
│   │   └── __init__.py
│   ├── urls/
│   │   ├── record_urls.py
│   │   └── __init__.py
│   └── views/
│       ├── record_views.py
│       └── __init__.py
└── users/
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── tests.py
    ├── views.py
    ├── __init__.py
    ├── management/
    │   ├── __init__.py
    │   └── commands/
    │       ├── smoke_api.py
    │       └── __init__.py
    ├── migrations/
    │   ├── 0001_initial.py
    │   └── __init__.py
    ├── permissions/
    │   ├── role_permissions.py
    │   └── __init__.py
    ├── serializers/
    │   ├── user_serializers.py
    │   └── __init__.py
    ├── services/
    │   └── __init__.py
    ├── urls/
    │   ├── auth_urls.py
    │   ├── user_urls.py
    │   └── __init__.py
    └── views/
        ├── auth_views.py
        ├── user_views.py
        └── __init__.py
```
