import os
from django.conf import settings
from django.db import models
from django.utils import timezone
from . import services as svc

LEVELS = [(1, "High"), (2, "Medium"), (3, "Low")]


class Ticket(models.Model):
    TYPES = [(x, x) for x in ["Incident", "Service Request", "Problem", "Change"]]
    CATEGORIES = [(x, x) for x in ["Hardware", "Software", "Network", "Access & Accounts", "Email", "Other"]]
    STATUS = [(x, x) for x in svc.STATUSES]

    title = models.CharField(max_length=200)
    description = models.TextField()
    type = models.CharField(max_length=20, choices=TYPES, default="Incident")
    category = models.CharField(max_length=50, choices=CATEGORIES, default="Other")
    impact = models.PositiveSmallIntegerField(choices=LEVELS, default=2)
    urgency = models.PositiveSmallIntegerField(choices=LEVELS, default=2)
    priority = models.CharField(max_length=2, default="P3", db_index=True)
    status = models.CharField(max_length=20, choices=STATUS, default="New", db_index=True)
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="requested_tickets")
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                 related_name="assigned_tickets")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    sla_due_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.pk:
            self.priority = svc.priority_for(self.impact, self.urgency)
            self.sla_due_at = svc.sla_due(self.priority, self.created_at)
        super().save(*args, **kwargs)

    @property
    def is_open(self):
        return self.status not in ("Resolved", "Closed")

    @property
    def breached(self):
        return bool(self.sla_due_at) and (self.resolved_at or timezone.now()) > self.sla_due_at

    @property
    def allowed_next(self):
        return svc.TRANSITIONS[self.status]

    def __str__(self):
        return f"#{self.id} {self.title}"


class Comment(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    body = models.TextField()
    is_internal = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["created_at"]


class History(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="history")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    field = models.CharField(max_length=50)
    old = models.CharField(max_length=200, blank=True)
    new = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name_plural = "history"


class Attachment(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField(upload_to="attachments/%Y/%m/")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    uploaded_at = models.DateTimeField(default=timezone.now)

    @property
    def filename(self):
        return os.path.basename(self.file.name)


class KBArticle(models.Model):
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=50, default="General")
    body = models.TextField()

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title
