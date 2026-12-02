from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import LostFoundItem

User = get_user_model()


def make_item(reporter, **overrides):
    data = {
        "reporter": reporter,
        "kind": LostFoundItem.LOST,
        "title": "Dompet hitam",
        "category": "bags",
        "description": "Dompet kulit hitam berisi KTM.",
        "location": "Perpustakaan pusat",
        "event_date": timezone.localdate(),
        "contact": "081234567890",
    }
    data.update(overrides)
    return LostFoundItem.objects.create(**data)


class LostFoundTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("andi", password="rahasia-123")
        self.other = User.objects.create_user("budi", password="rahasia-123")
        self.item = make_item(self.owner)

    def form_data(self, **overrides):
        data = {
            "kind": "found",
            "title": "Kunci motor",
            "category": "keys",
            "description": "Kunci dengan gantungan biru.",
            "location": "Parkiran fakultas",
            "event_date": timezone.localdate().isoformat(),
            "contact": "ID Line: budi99",
        }
        data.update(overrides)
        return data

    def test_list_is_public_and_shows_open_items(self):
        resolved = make_item(self.owner, title="Payung merah", status="resolved")
        response = self.client.get(reverse("lost_found:list"))
        self.assertContains(response, "Dompet hitam")
        self.assertNotContains(response, resolved.title)

    def test_list_status_all_includes_resolved(self):
        make_item(self.owner, title="Payung merah", status="resolved")
        response = self.client.get(reverse("lost_found:list"), {"status": "all"})
        self.assertContains(response, "Payung merah")

    def test_search_and_kind_filter(self):
        make_item(self.owner, title="Kunci motor", kind="found", category="keys")
        response = self.client.get(reverse("lost_found:list"), {"q": "kunci"})
        self.assertContains(response, "Kunci motor")
        self.assertNotContains(response, "Dompet hitam")

        response = self.client.get(reverse("lost_found:list"), {"jenis": "lost"})
        self.assertContains(response, "Dompet hitam")
        self.assertNotContains(response, "Kunci motor")

    def test_detail_hides_contact_from_anonymous(self):
        response = self.client.get(reverse("lost_found:detail", args=[self.item.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self.item.contact)

    def test_detail_shows_contact_to_logged_in_user(self):
        self.client.login(username="budi", password="rahasia-123")
        response = self.client.get(reverse("lost_found:detail", args=[self.item.pk]))
        self.assertContains(response, self.item.contact)

    def test_create_requires_login(self):
        url = reverse("lost_found:create")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_create_saves_item_with_current_user_as_reporter(self):
        self.client.login(username="budi", password="rahasia-123")
        response = self.client.post(reverse("lost_found:create"), self.form_data())
        item = LostFoundItem.objects.get(title="Kunci motor")
        self.assertRedirects(response, reverse("lost_found:detail", args=[item.pk]))
        self.assertEqual(item.reporter, self.other)
        self.assertEqual(item.status, LostFoundItem.OPEN)

    def test_create_rejects_future_date(self):
        self.client.login(username="budi", password="rahasia-123")
        tomorrow = (timezone.localdate() + timedelta(days=1)).isoformat()
        response = self.client.post(
            reverse("lost_found:create"), self.form_data(event_date=tomorrow)
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(LostFoundItem.objects.filter(title="Kunci motor").exists())

    def test_only_owner_can_update(self):
        url = reverse("lost_found:update", args=[self.item.pk])
        self.client.login(username="budi", password="rahasia-123")
        self.assertEqual(self.client.get(url).status_code, 404)

        self.client.login(username="andi", password="rahasia-123")
        response = self.client.post(url, self.form_data(title="Dompet cokelat"))
        self.assertRedirects(response, reverse("lost_found:detail", args=[self.item.pk]))
        self.item.refresh_from_db()
        self.assertEqual(self.item.title, "Dompet cokelat")

    def test_toggle_resolved_by_owner(self):
        url = reverse("lost_found:toggle_resolved", args=[self.item.pk])
        self.client.login(username="andi", password="rahasia-123")
        self.client.post(url)
        self.item.refresh_from_db()
        self.assertTrue(self.item.is_resolved)
        self.client.post(url)
        self.item.refresh_from_db()
        self.assertFalse(self.item.is_resolved)

    def test_toggle_resolved_by_other_user_is_404(self):
        self.client.login(username="budi", password="rahasia-123")
        response = self.client.post(
            reverse("lost_found:toggle_resolved", args=[self.item.pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_delete_by_owner_removes_item(self):
        self.client.login(username="andi", password="rahasia-123")
        response = self.client.post(reverse("lost_found:delete", args=[self.item.pk]))
        self.assertRedirects(response, reverse("lost_found:mine"))
        self.assertFalse(LostFoundItem.objects.filter(pk=self.item.pk).exists())

    def test_delete_requires_post(self):
        self.client.login(username="andi", password="rahasia-123")
        response = self.client.get(reverse("lost_found:delete", args=[self.item.pk]))
        self.assertEqual(response.status_code, 405)

    def test_my_items_only_lists_own_reports(self):
        make_item(self.other, title="Tumbler hijau")
        self.client.login(username="andi", password="rahasia-123")
        response = self.client.get(reverse("lost_found:mine"))
        self.assertContains(response, "Dompet hitam")
        self.assertNotContains(response, "Tumbler hijau")