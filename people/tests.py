
from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages
from django.test import TestCase
from django.urls import reverse

from people.models import NewsletterSubscriber


User = get_user_model()


class RegistrationTests(TestCase):

    def test_registration_creates_user_with_hashed_password(self):
        response = self.client.post(
            reverse("register view"),
            {
                "first_name": "Test",
                "last_name": "User",
                "username": "testuser",
                "email": "test@example.com",
                "password1": "ValidPassword!123",
                "password2": "ValidPassword!123",
            },
        )

        self.assertRedirects(response, reverse("login"))

        user = User.objects.get(username="testuser")

        self.assertTrue(
            user.check_password("ValidPassword!123")
        )
        self.assertNotEqual(
            user.password,
            "ValidPassword!123",
        )
        self.assertEqual(user.onboarding_status, "not_started")

    def test_registration_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("register view"),
            {
                "first_name": "Test",
                "last_name": "User",
                "username": "testuser",
                "email": "test@example.com",
                "password1": "PasswordOne!123",
                "password2": "PasswordTwo!123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="testuser").exists()
        )


class AuthenticationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="ValidPassword!123",
        )

    def test_login_with_valid_credentials(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "testuser",
                "password": "ValidPassword!123",
            },
        )

        self.assertRedirects(response, reverse("home"))
        self.assertTrue(
            "_auth_user_id" in self.client.session
        )

    def test_login_rejects_invalid_password(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "testuser",
                "password": "WrongPassword!123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_profile_requires_authentication(self):
        response = self.client.get(reverse("profile"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(
            reverse("home"),
            response.url,
        )


class NewsletterTests(TestCase):

    def test_subscription_normalizes_email(self):
        response = self.client.post(
            reverse("subscribe newsletter"),
            {"email": "  TEST@EXAMPLE.COM  "},
        )

        self.assertEqual(response.status_code, 302)

        subscriber = NewsletterSubscriber.objects.get()

        self.assertEqual(
            subscriber.email,
            "test@example.com",
        )
        self.assertTrue(subscriber.is_active)

    def test_active_duplicate_subscription_is_rejected(self):
        NewsletterSubscriber.objects.create(
            email="test@example.com",
        )

        response = self.client.post(
            reverse("subscribe newsletter"),
            {"email": "test@example.com"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            NewsletterSubscriber.objects.count(),
            1,
        )

        messages = list(get_messages(response.wsgi_request))

        self.assertTrue(
            any(
                "already subscribed" in str(message)
                for message in messages
            )
        )
