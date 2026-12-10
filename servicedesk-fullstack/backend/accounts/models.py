from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    END_USER, AGENT, ADMIN = "end_user", "agent", "admin"
    ROLES = [(END_USER, "End user"), (AGENT, "Agent"), (ADMIN, "Admin")]
    role = models.CharField(max_length=20, choices=ROLES, default=END_USER)
    department = models.CharField(max_length=80, default="General", blank=True)

    @property
    def is_support(self):
        return self.role in (self.AGENT, self.ADMIN)

    @property
    def display_name(self):
        return self.get_full_name() or self.username

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.ADMIN
        self.is_staff = self.role == self.ADMIN or self.is_superuser  # Django admin site access
        super().save(*args, **kwargs)

    def __str__(self):
        return self.display_name
