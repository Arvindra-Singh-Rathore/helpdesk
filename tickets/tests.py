from unittest.mock import patch

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from .models import Ticket


class TicketTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner", password="x")
        self.other = User.objects.create_user("other", password="x")
        group = Group.objects.create(name="Agents")
        self.agent1 = User.objects.create_user("agent1", password="x")
        self.agent2 = User.objects.create_user("agent2", password="x")
        group.user_set.add(self.agent1, self.agent2)
        self.ticket = Ticket.objects.create(title="T", description="D", created_by=self.owner)

    def test_user_cannot_view_someone_elses_ticket(self):
        self.client.force_login(self.other)
        response = self.client.get(reverse("ticket_detail", args=[self.ticket.pk]))
        self.assertEqual(response.status_code, 404)

    def test_normal_user_cannot_claim(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse("ticket_claim", args=[self.ticket.pk]))
        self.assertEqual(response.status_code, 403)

    def test_second_agent_cannot_take_claimed_ticket(self):
        url = reverse("ticket_claim", args=[self.ticket.pk])
        self.client.force_login(self.agent1)
        self.client.post(url)
        self.client.force_login(self.agent2)
        self.client.post(url)
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.assigned_to, self.agent1)

    def test_demo_login_never_signs_in_staff(self):
        User.objects.create_user("demo_user", password="x", is_staff=True)
        self.client.post(reverse("demo_login", args=["user"]))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_claim_records_the_time(self):
        self.client.force_login(self.agent1)
        self.client.post(reverse("ticket_claim", args=[self.ticket.pk]))
        self.ticket.refresh_from_db()
        self.assertIsNotNone(self.ticket.picked_up_at)

    def test_ticket_is_saved_when_ai_is_unavailable(self):
        self.client.force_login(self.owner)
        with patch("tickets.views.suggest", return_value=None):
            self.client.post(reverse("ticket_create"), {"title": "No AI", "description": "D"})
        ticket = Ticket.objects.get(title="No AI")
        self.assertEqual((ticket.category, ticket.priority), ("other", "medium"))
