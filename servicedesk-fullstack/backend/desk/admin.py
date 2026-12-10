from django.contrib import admin
from .models import Ticket, Comment, History, Attachment, KBArticle


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "priority", "status", "requester", "assignee", "sla_due_at")
    list_filter = ("status", "priority", "type", "category")
    search_fields = ("title", "description")
    inlines = [CommentInline]


admin.site.register([History, Attachment, KBArticle])
