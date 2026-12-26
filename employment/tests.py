from unittest.mock import patch
from django.db import IntegrityError
from django.urls import reverse

from employment.forms import EmployeeEditForm

from datetime import date
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from employment.forms import EmployeeCreateForm
from employment.models import EmployeeProfile, Employment, Role
from people.models import User


class EmployeeCreateTests(TestCase):

    def setUp(self):
        self.role = Role.objects.create(
            name="Software Developer",
            code="ROLE-001",
        )

        self.valid_data = {
            "first_name": "Test",
            "last_name": "Employee",
            "email": "employee@example.com",
            "date_of_birth": "1995-05-10",
            "role": str(self.role.pk),
            "job": "",
            "manager": "",
            "status": Employment.EmploymentStatus.ACTIVE,
            "employment_type": Employment.EmploymentType.FULL_TIME,
            "hire_date": "2026-01-01",
            "probation_end_date": "",
            "termination_date": "",
            "location": "Polokwane",
            "cost_center": "IT",
            "phone_number": "0123456789",
            "address_line_1": "123 Test Street",
            "address_line_2": "",
            "city": "Polokwane",
            "province": "Limpopo",
            "postal_code": "0700",
            "country": "South Africa",
            "emergency_contact_name": "Emergency Contact",
            "emergency_contact_phone": "0987654321",
        }

    def test_employee_creation_creates_all_related_records(self):
        form = EmployeeCreateForm(data=self.valid_data)

        self.assertTrue(form.is_valid(), form.errors)

        employment = form.save()

        user = employment.user
        profile = employment.profile

        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(Employment.objects.count(), 1)
        self.assertEqual(EmployeeProfile.objects.count(), 1)

        self.assertEqual(user.email, "employee@example.com")
        self.assertEqual(user.first_name, "Test")
        self.assertEqual(user.last_name, "Employee")

        self.assertFalse(user.check_password("ChangeMe123!"))
        self.assertNotEqual(user.password, "ChangeMe123!")

        self.assertEqual(employment.role, self.role)
        self.assertEqual(employment.employee_email, "employee@example.com")
        self.assertTrue(employment.employee_number.startswith("INKF-"))

        self.assertEqual(profile.first_name, "Test")
        self.assertEqual(profile.last_name, "Employee")
        self.assertEqual(profile.city, "Polokwane")

    def test_duplicate_employee_email_is_rejected(self):
        existing_user = User.objects.create_user(
            username="existing@example.com",
            email="existing@example.com",
            password="test-password",
        )

        Employment.objects.create(
            user=existing_user,
            employee_number="INKF-100001",
            employee_email="employee@example.com",
            role=self.role,
            hire_date=date(2025, 1, 1),
        )

        form = EmployeeCreateForm(data=self.valid_data)

        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_email_already_used_as_username_is_rejected(self):
        User.objects.create_user(
            username="employee@example.com",
            email="another@example.com",
            password="test-password",
        )

        form = EmployeeCreateForm(data=self.valid_data)

        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_terminated_employment_requires_termination_date(self):
        user = User.objects.create_user(
            username="terminated@example.com",
            password="test-password",
        )

        employment = Employment(
            user=user,
            employee_number="INKF-100002",
            role=self.role,
            status=Employment.EmploymentStatus.TERMINATED,
            hire_date=date(2025, 1, 1),
        )

        with self.assertRaises(ValidationError):
            employment.save()

    def test_termination_date_cannot_precede_hire_date(self):
        user = User.objects.create_user(
            username="invalid-date@example.com",
            password="test-password",
        )

        employment = Employment(
            user=user,
            employee_number="INKF-100003",
            role=self.role,
            status=Employment.EmploymentStatus.TERMINATED,
            hire_date=date(2025, 1, 1),
            termination_date=date(2024, 12, 31),
        )

        with self.assertRaises(ValidationError):
            employment.save()

    def test_valid_terminated_employment_can_be_saved(self):
        user = User.objects.create_user(
            username="valid-terminated@example.com",
            password="test-password",
        )

        employment = Employment.objects.create(
            employee_email="example@example.com",
            user=user,
            employee_number="INKF-100004",
            role=self.role,
            status=Employment.EmploymentStatus.TERMINATED,
            hire_date=date(2025, 1, 1),
            termination_date=date(2025, 12, 31),
        )

        self.assertEqual(
            employment.status,
            Employment.EmploymentStatus.TERMINATED,
        )

    def test_employee_creation_rolls_back_if_profile_creation_fails(self):
        form = EmployeeCreateForm(data=self.valid_data)

        self.assertTrue(form.is_valid(), form.errors)

        with patch(
            "employment.forms.EmployeeProfile.objects.create",
            side_effect=IntegrityError("Simulated profile creation failure"),
        ):
            with self.assertRaises(IntegrityError):
                form.save()

        self.assertFalse(
            User.objects.filter(username="employee@example.com").exists()
        )
        self.assertEqual(Employment.objects.count(), 0)
        self.assertEqual(EmployeeProfile.objects.count(), 0)


class EmployeeEditTests(TestCase):

    def setUp(self):
        self.role = Role.objects.create(
            name="Software Developer",
            code="ROLE-001",
        )

        self.user = User.objects.create_user(
            username="employee@example.com",
            email="employee@example.com",
            first_name="Original",
            last_name="Employee",
            password="test-password",
        )

        self.employment = Employment.objects.create(
            user=self.user,
            employee_number="INKF-200001",
            employee_email="employee@example.com",
            role=self.role,
            hire_date=date(2025, 1, 1),
        )

        self.profile = EmployeeProfile.objects.create(
            employment=self.employment,
            first_name="Original",
            last_name="Employee",
            city="Polokwane",
            province="Limpopo",
        )

        self.valid_data = {
            "first_name": "Updated",
            "last_name": "Employee",
            "email": "updated@example.com",
            "date_of_birth": "1995-05-10",
            "role": str(self.role.pk),
            "job": "",
            "manager": "",
            "status": Employment.EmploymentStatus.ACTIVE,
            "employment_type": Employment.EmploymentType.FULL_TIME,
            "hire_date": "2025-01-01",
            "probation_end_date": "",
            "termination_date": "",
            "location": "Johannesburg",
            "cost_center": "IT",
            "phone_number": "0123456789",
            "address_line_1": "123 Test Street",
            "address_line_2": "",
            "city": "Johannesburg",
            "province": "Gauteng",
            "postal_code": "2000",
            "country": "South Africa",
            "emergency_contact_name": "Emergency Contact",
            "emergency_contact_phone": "0987654321",
        }

    def test_employee_edit_updates_all_related_records(self):
        form = EmployeeEditForm(
            data=self.valid_data,
            employee=self.employment,
        )

        self.assertTrue(form.is_valid(), form.errors)

        form.save()

        self.user.refresh_from_db()
        self.employment.refresh_from_db()
        self.profile.refresh_from_db()

        self.assertEqual(self.user.first_name, "Updated")
        self.assertEqual(self.user.email, "updated@example.com")
        self.assertEqual(self.user.username, "updated@example.com")

        self.assertEqual(
            self.employment.employee_email,
            "updated@example.com",
        )
        self.assertEqual(self.employment.location, "Johannesburg")

        self.assertEqual(self.profile.first_name, "Updated")
        self.assertEqual(self.profile.city, "Johannesburg")
        self.assertEqual(self.profile.province, "Gauteng")

    def test_employee_can_keep_existing_email(self):
        self.valid_data["email"] = "employee@example.com"

        form = EmployeeEditForm(
            data=self.valid_data,
            employee=self.employment,
        )

        self.assertTrue(form.is_valid(), form.errors)

    def test_employee_cannot_use_another_employees_email(self):
        other_user = User.objects.create_user(
            username="other@example.com",
            email="other@example.com",
            password="test-password",
        )

        Employment.objects.create(
            user=other_user,
            employee_number="INKF-200002",
            employee_email="other@example.com",
            role=self.role,
            hire_date=date(2025, 1, 1),
        )

        self.valid_data["email"] = "other@example.com"

        form = EmployeeEditForm(
            data=self.valid_data,
            employee=self.employment,
        )

        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_employee_cannot_use_another_users_username(self):
        User.objects.create_user(
            username="another@example.com",
            email="another@example.com",
            password="test-password",
        )

        self.valid_data["email"] = "another@example.com"

        form = EmployeeEditForm(
            data=self.valid_data,
            employee=self.employment,
        )

        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_employee_cannot_select_themselves_as_manager(self):
        self.valid_data["manager"] = str(self.employment.pk)

        form = EmployeeEditForm(
            data=self.valid_data,
            employee=self.employment,
        )

        self.assertFalse(form.is_valid())
        self.assertIn("manager", form.errors)

    def test_employee_edit_rolls_back_if_profile_update_fails(self):
        form = EmployeeEditForm(
            data=self.valid_data,
            employee=self.employment,
        )

        self.assertTrue(form.is_valid(), form.errors)

        with patch.object(
            EmployeeProfile,
            "save",
            side_effect=IntegrityError("Simulated profile update failure"),
        ):
            with self.assertRaises(IntegrityError):
                form.save()

        self.user.refresh_from_db()
        self.employment.refresh_from_db()
        self.profile.refresh_from_db()

        self.assertEqual(self.user.email, "employee@example.com")
        self.assertEqual(self.user.first_name, "Original")

        self.assertEqual(
            self.employment.employee_email,
            "employee@example.com",
        )

        self.assertEqual(self.profile.first_name, "Original")


class EmployeeViewAccessTests(TestCase):

    def setUp(self):
        self.role = Role.objects.create(
            name="View Test Developer",
            code="ROLE-100",
        )

        self.user = User.objects.create_user(
            username="viewemployee@example.com",
            email="viewemployee@example.com",
            password="test-password",
        )

        self.employment = Employment.objects.create(
            user=self.user,
            employee_number="INKF-300001",
            employee_email="viewemployee@example.com",
            role=self.role,
            hire_date=date(2025, 1, 1),
        )

        EmployeeProfile.objects.create(
            employment=self.employment,
            first_name="View",
            last_name="Employee",
        )

    def test_employee_detail_requires_authentication(self):
        url = reverse(
            "employee_detail",
            kwargs={"id": self.employment.pk},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)
        self.assertIn(url, response.url)

    def test_employee_edit_requires_authentication(self):
        url = reverse(
            "employee_edit",
            kwargs={"id": self.employment.pk},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)
        self.assertIn(url, response.url)

    def test_employee_delete_requires_authentication(self):
        url = reverse(
            "employee_delete",
            kwargs={"id": self.employment.pk},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)
        self.assertIn(url, response.url)

    def test_employee_profile_requires_authentication(self):
        url = reverse("employee_profile")

        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)
        self.assertIn(url, response.url)

    def employee_creation_data(self):
        return {
            "first_name": "Test",
            "last_name": "Employee",
            "email": "newemployee@example.com",
            "date_of_birth": "1995-05-10",
            "role": str(self.role.pk),
            "job": "",
            "manager": "",
            "status": Employment.EmploymentStatus.ACTIVE,
            "employment_type": Employment.EmploymentType.FULL_TIME,
            "hire_date": "2026-01-01",
            "probation_end_date": "",
            "termination_date": "",
            "location": "Polokwane",
            "cost_center": "IT",
            "phone_number": "0123456789",
            "address_line_1": "123 Test Street",
            "address_line_2": "",
            "city": "Polokwane",
            "province": "Limpopo",
            "postal_code": "0700",
            "country": "South Africa",
            "emergency_contact_name": "Emergency Contact",
            "emergency_contact_phone": "0987654321",
        }

    def test_employee_create_requires_authentication(self):
        url = reverse("employee-create")

        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)
        self.assertIn(url, response.url)

    def test_unauthenticated_user_cannot_create_employee(self):
        url = reverse("employee-create")

        response = self.client.post(url, self.employee_creation_data())

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            User.objects.filter(username="newemployee@example.com").exists()
        )

    def test_non_staff_user_cannot_access_employee_creation(self):
        self.client.force_login(self.user)

        url = reverse("employee-create")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 403)

    def test_non_staff_user_cannot_create_employee(self):
        self.client.force_login(self.user)

        url = reverse("employee-create")
        response = self.client.post(url, self.employee_creation_data())

        self.assertEqual(response.status_code, 403)
        self.assertFalse(
            User.objects.filter(username="newemployee@example.com").exists()
        )

    def test_staff_user_can_access_employee_creation(self):
        staff_user = User.objects.create_user(
            username="staff@example.com",
            email="staff@example.com",
            password="StaffTestPassword123!",
            is_staff=True,
        )

        self.client.force_login(staff_user)

        url = reverse("employee-create")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

    def test_staff_user_can_create_employee_without_default_password(self):
        staff_user = User.objects.create_user(
            username="staff@example.com",
            email="staff@example.com",
            password="StaffTestPassword123!",
            is_staff=True,
        )

        self.client.force_login(staff_user)

        url = reverse("employee-create")
        response = self.client.post(url, self.employee_creation_data())

        employee_user = User.objects.get(
            username="newemployee@example.com"
        )

        self.assertTrue(
            Employment.objects.filter(
                employee_email="newemployee@example.com"
            ).exists()
        )
        self.assertFalse(employee_user.has_usable_password())
