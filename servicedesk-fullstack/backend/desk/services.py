from datetime import timedelta
from django.db.models import Count, Q
from django.utils import timezone

STATUSES = ["New", "Assigned", "In Progress", "On Hold", "Resolved", "Closed"]
TRANSITIONS = {
    "New": ["Assigned", "In Progress"],
    "Assigned": ["In Progress", "On Hold", "Resolved"],
    "In Progress": ["On Hold", "Resolved"],
    "On Hold": ["In Progress"],
    "Resolved": ["Closed", "In Progress"],
    "Closed": [],
}
SLA_HOURS = {"P1": 4, "P2": 8, "P3": 24, "P4": 72}


def priority_for(impact, urgency):
    """Impact x urgency matrix, 1 = high ... 3 = low."""
    return {2: "P1", 3: "P2", 4: "P3"}.get(int(impact) + int(urgency), "P4")


def sla_due(priority, start=None):
    return (start or timezone.now()) + timedelta(hours=SLA_HOURS[priority])


def pick_agent():
    """Load-balanced auto-assignment: the agent with the fewest open tickets."""
    from accounts.models import User
    return (User.objects.filter(role="agent", is_active=True)
            .annotate(load=Count("assigned_tickets", filter=~Q(assigned_tickets__status__in=["Resolved", "Closed"])))
            .order_by("load", "id").first())


def log(ticket, actor, field, old, new):
    from .models import History
    History.objects.create(ticket=ticket, actor=actor, field=field,
                           old="" if old is None else str(old), new="" if new is None else str(new))


def kb_search(text, limit=None):
    from .models import KBArticle
    words = [w for w in text.lower().split() if len(w) > 2]
    if not words:
        return KBArticle.objects.none()
    cond = Q()
    for w in words:
        cond |= Q(title__icontains=w) | Q(body__icontains=w)
    qs = KBArticle.objects.filter(cond).distinct()
    return qs[:limit] if limit else qs
