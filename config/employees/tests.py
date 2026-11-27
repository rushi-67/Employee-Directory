import json
from datetime import date

from django.test import TestCase
from django.urls import reverse

from .models import Department, Employee


class EmployeeDirectoryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.department, _ = Department.objects.get_or_create(
            code="ENG", defaults={"name": "Engineering"}
        )
        cls.employee = Employee.objects.create(
            first_name="Asha",
            last_name="Rao",
            email="asha@example.com",
            phone="+911234567890",
            role="Developer",
            department=cls.department,
            joining_date=date(2024, 3, 12),
            salary="65000.00",
            is_active=True,
        )

    def test_directory_displays_employee_inside_responsive_table(self):
        response = self.client.get(reverse("employee_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Asha Rao")
        self.assertContains(response, "table-scroll")
        self.assertContains(response, "styles.css")

    def test_form_renders_fields_in_grid(self):
        response = self.client.get(reverse("employee_create"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "form-grid")
        self.assertContains(response, 'name="joining_date"')

    def test_department_endpoint_lists_departments(self):
        response = self.client.get(reverse("api_departments"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["results"][0]["code"], "ENG")

    def test_employee_api_search_and_status_filter(self):
        response = self.client.get(reverse("api_employees"), {"q": "asha", "status": "active"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(response.json()["results"][0]["email"], "asha@example.com")

    def test_employee_api_creates_and_validates_employee(self):
        payload = {
            "first_name": "Mira",
            "last_name": "Sen",
            "email": "mira@example.com",
            "phone": "",
            "role": "Analyst",
            "department": self.department.pk,
            "joining_date": "2025-01-10",
            "salary": "50000.00",
            "is_active": True,
        }
        response = self.client.post(
            reverse("api_employees"),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(response.json()["full_name"], "Mira Sen")

        payload["email"] = self.employee.email
        response = self.client.post(
            reverse("api_employees"),
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.json()["fields"])

    def test_employee_api_patch_and_delete(self):
        detail_url = reverse("api_employee_detail", args=[self.employee.pk])
        response = self.client.patch(
            detail_url,
            data=json.dumps({"is_active": False}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200, response.content)
        self.employee.refresh_from_db()
        self.assertFalse(self.employee.is_active)

        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Employee.objects.filter(pk=self.employee.pk).exists())

    def test_employee_api_returns_json_errors(self):
        missing = self.client.get(reverse("api_employee_detail", args=[99999]))
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json()["error"], "Employee not found")

        invalid = self.client.post(
            reverse("api_employees"), data="{bad json", content_type="application/json"
        )
        self.assertEqual(invalid.status_code, 400)
        self.assertIn("Invalid JSON", invalid.json()["error"])
