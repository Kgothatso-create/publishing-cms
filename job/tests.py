from django.contrib.auth import get_user_model
from django.db.models.deletion import ProtectedError
from django.urls import reverse

from django.db import IntegrityError, transaction
from django.test import TestCase

from job.forms import DepartmentCreateForm, JobCreateForm
from job.models import Department, Job


class DepartmentCreationTests(TestCase):

    def test_department_form_creates_department_with_generated_code(self):
        form = DepartmentCreateForm(data={
            "name": "Engineering",
            "description": "Software development department",
            "is_active": True,
        })

        self.assertTrue(form.is_valid(), form.errors)

        department = form.save()

        self.assertEqual(department.name, "Engineering")
        self.assertEqual(department.code, "DEP-001")
        self.assertTrue(department.is_active)

    def test_department_codes_increment(self):
        Department.objects.create(
            name="Human Resources",
            code="DEP-001",
        )

        form = DepartmentCreateForm(data={
            "name": "Finance",
            "description": "",
            "is_active": True,
        })

        self.assertTrue(form.is_valid(), form.errors)

        department = form.save()

        self.assertEqual(department.code, "DEP-002")

    def test_duplicate_department_name_is_rejected(self):
        Department.objects.create(
            name="Engineering",
            code="DEP-001",
        )

        form = DepartmentCreateForm(data={
            "name": "Engineering",
            "description": "",
            "is_active": True,
        })

        self.assertFalse(form.is_valid())
        self.assertIn("name", form.errors)

    def test_duplicate_department_code_is_rejected_by_database(self):
        Department.objects.create(
            name="Engineering",
            code="DEP-001",
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Department.objects.create(
                    name="Finance",
                    code="DEP-001",
                )


class JobCreationTests(TestCase):

    def setUp(self):
        self.department = Department.objects.create(
            name="Engineering",
            code="DEP-001",
        )

    def test_job_form_creates_job_with_generated_code(self):
        form = JobCreateForm(data={
            "title": "Python Developer",
            "description": "Develops Django applications",
            "department": str(self.department.pk),
            "is_active": True,
            "level": "MID",
            "grade": "G3",
        })

        self.assertTrue(form.is_valid(), form.errors)

        job = form.save()

        self.assertEqual(job.title, "Python Developer")
        self.assertEqual(job.job_code, "IF-00001")
        self.assertEqual(job.department, self.department)

    def test_job_codes_increment(self):
        Job.objects.create(
            job_code="IF-00001",
            title="Backend Developer",
            department=self.department,
        )

        form = JobCreateForm(data={
            "title": "Frontend Developer",
            "description": "",
            "department": str(self.department.pk),
            "is_active": True,
            "level": "MID",
            "grade": "G2",
        })

        self.assertTrue(form.is_valid(), form.errors)

        job = form.save()

        self.assertEqual(job.job_code, "IF-00002")

    def test_duplicate_job_code_is_rejected_by_database(self):
        Job.objects.create(
            job_code="IF-00001",
            title="Backend Developer",
            department=self.department,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Job.objects.create(
                    job_code="IF-00001",
                    title="Frontend Developer",
                    department=self.department,
                )

    def test_job_title_must_be_unique_within_department(self):
        Job.objects.create(
            job_code="IF-00001",
            title="Python Developer",
            department=self.department,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Job.objects.create(
                    job_code="IF-00002",
                    title="Python Developer",
                    department=self.department,
                )

    def test_same_job_title_is_allowed_in_another_department(self):
        other_department = Department.objects.create(
            name="Technology",
            code="DEP-002",
        )

        job = Job.objects.create(
            job_code="IF-00001",
            title="Python Developer",
            department=self.department,
        )

        other_job = Job.objects.create(
            job_code="IF-00002",
            title="Python Developer",
            department=other_department,
        )

        self.assertNotEqual(job.department, other_job.department)
        self.assertEqual(job.title, other_job.title)


class DepartmentDeletionTests(TestCase):

    def setUp(self):
        User = get_user_model()

        self.user = User.objects.create_user(
            username="jobtester@example.com",
            email="jobtester@example.com",
            password="test-password",
        )

        self.client.force_login(self.user)

        self.department = Department.objects.create(
            name="Engineering",
            code="DEP-001",
        )

    def test_department_with_jobs_cannot_be_deleted_through_view(self):
        Job.objects.create(
            job_code="IF-00001",
            title="Python Developer",
            department=self.department,
        )

        url = reverse(
            "department_delete",
            kwargs={"id": self.department.pk},
        )

        response = self.client.post(url)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.url,
            reverse(
                "department_detail",
                kwargs={"id": self.department.pk},
            ),
        )

        self.assertTrue(
            Department.objects.filter(pk=self.department.pk).exists()
        )

    def test_department_without_jobs_can_be_deleted(self):
        url = reverse(
            "department_delete",
            kwargs={"id": self.department.pk},
        )

        response = self.client.post(url)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("department_list"))

        self.assertFalse(
            Department.objects.filter(pk=self.department.pk).exists()
        )

    def test_department_deletion_page_displays_job_association(self):
        Job.objects.create(
            job_code="IF-00001",
            title="Python Developer",
            department=self.department,
        )

        url = reverse(
            "department_delete",
            kwargs={"id": self.department.pk},
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["has_jobs"])

    def test_database_protects_department_from_deletion(self):
        Job.objects.create(
            job_code="IF-00001",
            title="Python Developer",
            department=self.department,
        )

        with self.assertRaises(ProtectedError):
            with transaction.atomic():
                self.department.delete()
