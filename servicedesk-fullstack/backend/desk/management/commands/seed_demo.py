from django.core.management.base import BaseCommand
from accounts.models import User
from desk.models import Ticket, KBArticle
from desk import services as svc

USERS = [
    ("admin", "Ada", "Admin", "admin", "IT", "admin123"),
    ("agent1", "Sam", "Support", "agent", "IT", "agent123"),
    ("agent2", "Priya", "Patel", "agent", "IT", "agent123"),
    ("user", "Uma", "User", "end_user", "Finance", "user123"),
]
KB = [
    ("Reset your VPN password", "Access & Accounts", "Open the self-service portal, choose 'Forgot password' and verify with your phone. Wait 5 minutes before reconnecting to the VPN."),
    ("Printer is offline or not printing", "Hardware", "Check the cable or Wi-Fi, restart the printer, then remove and re-add it in Settings > Printers. Clear stuck jobs from the queue."),
    ("Outlook keeps asking for a password", "Email", "Close Outlook, clear saved credentials in Credential Manager, then sign in again. If it persists, create a new mail profile."),
    ("Laptop is slow or freezing", "Hardware", "Restart, close unused apps, keep 15% of the disk free, and install pending updates."),
    ("Wi-Fi keeps disconnecting", "Network", "Forget the network and reconnect, update the Wi-Fi driver, and move closer to the access point."),
]


class Command(BaseCommand):
    help = "Create demo users, knowledge base articles and tickets (safe to run repeatedly)."

    def handle(self, *args, **opts):
        if User.objects.exists():
            self.stdout.write("Data already present, skipping.")
            return
        u = {}
        for username, first, last, role, dept, pw in USERS:
            user = User(username=username, first_name=first, last_name=last, role=role, department=dept,
                        email=f"{username}@example.com")
            user.set_password(pw)
            user.save()
            u[username] = user
        for title, cat, body in KB:
            KBArticle.objects.create(title=title, category=cat, body=body)
        for title, cat, imp, urg, agent, status in [
            ("VPN will not connect from home", "Network", 2, 1, "agent1", "In Progress"),
            ("Need Adobe Acrobat installed", "Software", 3, 3, "agent2", "Assigned"),
            ("Finance shared drive unreachable", "Network", 1, 1, "agent1", "Assigned"),
        ]:
            t = Ticket.objects.create(title=title, description=title + ". Please help as soon as possible.",
                                      category=cat, impact=imp, urgency=urg, requester=u["user"],
                                      assignee=u[agent], status=status)
            svc.log(t, u["user"], "created", None, "New")
        self.stdout.write(self.style.SUCCESS("Demo data created."))
