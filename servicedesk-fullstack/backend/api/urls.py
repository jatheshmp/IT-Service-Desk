from django.urls import path
from . import views as v

urlpatterns = [
    path("health/", v.health),
    path("auth/login/", v.login),
    path("auth/logout/", v.logout),
    path("auth/me/", v.me),
    path("dashboard/", v.dashboard),
    path("tickets/", v.tickets),
    path("tickets/export/", v.export_csv),
    path("tickets/<int:pk>/", v.ticket_detail),
    path("tickets/<int:pk>/comments/", v.add_comment),
    path("tickets/<int:pk>/update/", v.update_ticket),
    path("attachments/<int:pk>/", v.download_attachment),
    path("agents/", v.agents),
    path("kb/", v.kb),
    path("kb/suggest/", v.kb_suggest),
    path("users/", v.users),
]
