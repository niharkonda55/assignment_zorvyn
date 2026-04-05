"""
Hit every public API surface with DRF APIClient (no live server).
Run: python manage.py smoke_api
"""
from datetime import date

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from rest_framework import status
from rest_framework.test import APIClient

from finance.models import FinancialRecord, TransactionType
from users.models import UserRole

User = get_user_model()


def _cleanup_smoke_data(created_record_ids):
    """Remove smoke users and any related financial rows (PROTECT-safe order)."""
    FinancialRecord.objects.filter(id__in=created_record_ids).delete()
    FinancialRecord.objects.filter(category="smoke_cat").delete()
    FinancialRecord.objects.filter(created_by__username__startswith="smoke_").delete()
    User.objects.filter(username__startswith="smoke_").delete()


class Command(BaseCommand):
    help = "Smoke-test all API endpoints and print PASS/FAIL lines"

    def handle(self, *args, **options):
        created_record_ids = []
        results = []

        def ok(name, cond, detail=""):
            results.append((name, cond, detail))
            sym = "PASS" if cond else "FAIL"
            self.stdout.write(f"[{sym}] {name}" + (f" | {detail}" if detail else ""))

        def track_record_response(response):
            if response.status_code == status.HTTP_201_CREATED and response.data:
                rid = response.data.get("id")
                if rid is not None:
                    created_record_ids.append(rid)

        try:
            _cleanup_smoke_data([])

            admin = User.objects.create_user(
                username="smoke_admin",
                password="SmokePass123",
                role=UserRole.ADMIN,
            )
            User.objects.create_user(
                username="smoke_analyst",
                password="SmokePass123",
                role=UserRole.ANALYST,
            )
            User.objects.create_user(
                username="smoke_viewer",
                password="SmokePass123",
                role=UserRole.VIEWER,
            )

            c = APIClient()

            r = c.post("/api/auth/login", {"username": "nope", "password": "bad"}, format="json")
            ok("POST /api/auth/login invalid creds", r.status_code == status.HTTP_401_UNAUTHORIZED)

            r = c.post("/api/auth/login", {"username": "smoke_admin", "password": "SmokePass123"}, format="json")
            ok("POST /api/auth/login admin", r.status_code == status.HTTP_200_OK and "access" in r.data)
            access_admin = r.data["access"] if r.status_code == 200 else ""
            refresh = r.data.get("refresh", "")

            r = c.post("/api/auth/refresh", {"refresh": refresh}, format="json")
            ok("POST /api/auth/refresh", r.status_code == status.HTTP_200_OK and "access" in r.data)

            r = c.get("/api/dashboard/summary")
            ok("GET /api/dashboard/summary no auth -> 401", r.status_code == status.HTTP_401_UNAUTHORIZED)

            c.credentials(HTTP_AUTHORIZATION=f"Bearer {access_admin}")
            r = c.get("/api/users")
            ok("GET /api/users admin", r.status_code == status.HTTP_200_OK)

            r = c.post(
                "/api/users",
                {
                    "username": "smoke_created",
                    "email": "sc@example.com",
                    "password": "SmokePass123",
                    "role": UserRole.VIEWER,
                    "is_active": True,
                },
                format="json",
            )
            ok("POST /api/users admin", r.status_code == status.HTTP_201_CREATED)
            new_id = r.data["id"] if r.status_code == 201 else None

            r = c.get(f"/api/users/{new_id}")
            ok("GET /api/users/{id} admin", r.status_code == status.HTTP_200_OK)

            r = c.put(
                f"/api/users/{new_id}",
                {
                    "username": "smoke_created",
                    "email": "sc@example.com",
                    "first_name": "",
                    "last_name": "",
                    "role": UserRole.ANALYST,
                    "is_active": True,
                },
                format="json",
            )
            ok("PUT /api/users/{id} admin", r.status_code == status.HTTP_200_OK)

            r = c.delete(f"/api/users/{new_id}")
            ok("DELETE /api/users/{id} admin", r.status_code in (status.HTTP_204_NO_CONTENT, status.HTTP_200_OK))

            r = c.post(
                "/api/records",
                {
                    "amount": "10.00",
                    "type": TransactionType.INCOME,
                    "category": "smoke_cat",
                    "date": str(date.today()),
                    "notes": "smoke",
                },
                format="json",
            )
            track_record_response(r)
            ok("POST /api/records admin", r.status_code == status.HTTP_201_CREATED)
            rid = r.data["id"] if r.status_code == 201 else None

            r = c.get("/api/records")
            ok("GET /api/records admin", r.status_code == status.HTTP_200_OK)

            r = c.get(f"/api/records/{rid}")
            ok("GET /api/records/{id} admin", r.status_code == status.HTTP_200_OK)

            r = c.put(
                f"/api/records/{rid}",
                {
                    "amount": "11.00",
                    "type": TransactionType.INCOME,
                    "category": "smoke_cat",
                    "date": str(date.today()),
                    "notes": "updated",
                },
                format="json",
            )
            ok("PUT /api/records/{id} admin", r.status_code == status.HTTP_200_OK)

            r = c.delete(f"/api/records/{rid}")
            ok("DELETE /api/records/{id} admin (soft)", r.status_code in (status.HTTP_204_NO_CONTENT, status.HTTP_200_OK))

            r = c.get("/api/dashboard/summary")
            ok("GET /api/dashboard/summary admin", r.status_code == status.HTTP_200_OK)

            c.credentials()
            r = c.post("/api/auth/login", {"username": "smoke_analyst", "password": "SmokePass123"}, format="json")
            tok_a = r.data.get("access", "")
            c.credentials(HTTP_AUTHORIZATION=f"Bearer {tok_a}")
            r = c.get("/api/records")
            ok("GET /api/records analyst", r.status_code == status.HTTP_200_OK)
            r = c.post(
                "/api/records",
                {"amount": "1", "type": "income", "category": "x", "date": str(date.today())},
                format="json",
            )
            ok("POST /api/records analyst -> 403", r.status_code == status.HTTP_403_FORBIDDEN)
            r = c.get("/api/users")
            ok("GET /api/users analyst -> 403", r.status_code == status.HTTP_403_FORBIDDEN)
            r = c.get("/api/dashboard/summary")
            ok("GET /api/dashboard/summary analyst", r.status_code == status.HTTP_200_OK)

            c.credentials()
            r = c.post("/api/auth/login", {"username": "smoke_viewer", "password": "SmokePass123"}, format="json")
            tok_v = r.data.get("access", "")
            c.credentials(HTTP_AUTHORIZATION=f"Bearer {tok_v}")
            r = c.get("/api/dashboard/summary")
            ok("GET /api/dashboard/summary viewer", r.status_code == status.HTTP_200_OK)
            r = c.get("/api/records")
            ok("GET /api/records viewer -> 403", r.status_code == status.HTTP_403_FORBIDDEN)

            c.credentials(HTTP_AUTHORIZATION=f"Bearer {access_admin}")
            r = c.post(
                "/api/records",
                {"amount": "-1", "type": "bad", "category": "x", "date": str(date.today())},
                format="json",
            )
            track_record_response(r)
            ok("POST /api/records invalid body -> 400", r.status_code == status.HTTP_400_BAD_REQUEST)

            self.stdout.write("")
            failed = [n for n, p, _ in results if not p]
            if failed:
                self.stdout.write(self.style.ERROR(f"Failed: {', '.join(failed)}"))
            else:
                self.stdout.write(self.style.SUCCESS(f"All {len(results)} checks passed."))

        finally:
            _cleanup_smoke_data(created_record_ids)
