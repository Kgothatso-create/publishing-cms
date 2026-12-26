
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from articles.models import Article, Category


User = get_user_model()


class ArticleTestBase(TestCase):

    def setUp(self):
        self.author = User.objects.create_user(
            username="author",
            email="author@example.com",
            password="ValidPassword!123",
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="ValidPassword!123",
        )

        self.staff_user = User.objects.create_user(
            username="staffuser",
            email="staff@example.com",
            password="ValidPassword!123",
            is_staff=True,
        )

        self.category = Category.objects.create(
            name="Technology",
            slug="technology",
            description="Technology articles",
        )

        self.article = Article.objects.create(
            category=self.category,
            author=self.author,
            title="Original Article",
            slug="original-article",
            body="Original article content.",
        )


class ArticleCreationTests(ArticleTestBase):

    def test_authenticated_user_can_create_article(self):
        self.client.force_login(self.author)

        response = self.client.post(
            reverse("article-create"),
            {
                "category": self.category.pk,
                "title": "My New Article",
                "body": "Article content.",
            },
        )

        article = Article.objects.get(slug="my-new-article")

        self.assertRedirects(
            response,
            reverse("view article", kwargs={"slug": article.slug}),
        )
        self.assertEqual(article.author, self.author)
        self.assertEqual(article.status, Article.STATUS_DRAFT)
        self.assertFalse(article.is_featured)

    def test_unauthenticated_user_cannot_create_article(self):
        response = self.client.get(reverse("article-create"))

        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)


class ArticleEditingTests(ArticleTestBase):

    def test_author_can_edit_own_article(self):
        self.client.force_login(self.author)

        response = self.client.post(
            reverse(
                "article-edit",
                kwargs={"slug": self.article.slug},
            ),
            {
                "category": self.category.pk,
                "title": "Updated Article",
                "body": "Updated article content.",
            },
        )

        self.assertRedirects(
            response,
            reverse("view article", kwargs={"slug": self.article.slug}),
        )

        self.article.refresh_from_db()

        self.assertEqual(self.article.title, "Updated Article")
        self.assertEqual(
            self.article.body,
            "Updated article content.",
        )

    def test_other_user_cannot_edit_article(self):
        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse(
                "article-edit",
                kwargs={"slug": self.article.slug},
            )
        )

        self.assertEqual(response.status_code, 404)


class ArticlePublishingTests(ArticleTestBase):

    def test_author_can_publish_own_article(self):
        self.client.force_login(self.author)

        response = self.client.get(
            reverse(
                "publish article",
                kwargs={"slug": self.article.slug},
            )
        )

        self.article.refresh_from_db()

        self.assertRedirects(
            response,
            reverse("view article", kwargs={"slug": self.article.slug}),
        )
        self.assertEqual(
            self.article.status,
            Article.STATUS_PUBLISHED,
        )
        self.assertIsNotNone(self.article.published_at)

    def test_other_user_cannot_publish_article(self):
        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse(
                "publish article",
                kwargs={"slug": self.article.slug},
            )
        )

        self.assertEqual(response.status_code, 404)

        self.article.refresh_from_db()

        self.assertEqual(
            self.article.status,
            Article.STATUS_DRAFT,
        )


class ArticleModerationTests(ArticleTestBase):

    def test_staff_user_can_approve_article(self):
        self.client.force_login(self.staff_user)

        response = self.client.get(
            reverse(
                "approve_article",
                kwargs={"slug": self.article.slug},
            )
        )

        self.article.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            self.article.status,
            Article.STATUS_PUBLISHED,
        )
        self.assertEqual(
            self.article.review_status,
            Article.REVIEW_REVIEWED,
        )
        self.assertIsNotNone(self.article.last_reviewed_at)

    def test_staff_user_can_reject_article(self):
        self.client.force_login(self.staff_user)

        response = self.client.get(
            reverse(
                "reject_article",
                kwargs={"slug": self.article.slug},
            )
        )

        self.article.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            self.article.status,
            Article.STATUS_DRAFT,
        )
        self.assertEqual(
            self.article.review_status,
            Article.REVIEW_REVIEWED,
        )

    def test_non_staff_user_cannot_approve_article(self):
        self.client.force_login(self.author)

        response = self.client.get(
            reverse(
                "approve_article",
                kwargs={"slug": self.article.slug},
            )
        )

        self.assertEqual(response.status_code, 302)

        self.article.refresh_from_db()

        self.assertEqual(
            self.article.status,
            Article.STATUS_DRAFT,
        )
