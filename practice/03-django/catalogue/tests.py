from django.test import TestCase
from django.urls import reverse
from .models import Book

class CatalogTest(TestCase):
    def test_empty_and_missing(self):
        self.assertContains(self.client.get("/"), "暂无图书")
        self.assertEqual(self.client.get("/books/9/").status_code, 404)

    def test_detail(self):
        item = Book.objects.create(title="Web & 数据", stock=0)
        url = reverse("book", args=[item.pk])
        self.assertContains(self.client.get("/"), url)
        self.assertContains(self.client.get(url), "Web &amp; 数据")
        self.assertContains(self.client.get(url), "可借 0 本")
        self.assertEqual(self.client.post(url).status_code, 405)
