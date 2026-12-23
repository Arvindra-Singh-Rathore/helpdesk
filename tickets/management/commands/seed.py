from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand, CommandError

from tickets.models import Ticket


class Command(BaseCommand):
    help = "Create demo accounts and tickets (local development only)."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Demo accounts are only created when DEBUG=True.")
        agents, _ = Group.objects.get_or_create(name="Agents")
        accounts = {}
        for name in ("demo_user", "demo_agent", "demo_admin"):
            user, _ = User.objects.get_or_create(username=name)
            user.set_password("demo-pass-123")
            user.is_staff = user.is_superuser = name == "demo_admin"
            user.save()
            accounts[name] = user
        accounts["demo_agent"].groups.add(agents)
        for title, priority in (("Wi-Fi not connecting", "high"), ("Need a new mouse", "low")):
            Ticket.objects.get_or_create(
                title=title,
                created_by=accounts["demo_user"],
                defaults={"description": title, "priority": priority},
            )
        self.stdout.write("Demo data ready.")
