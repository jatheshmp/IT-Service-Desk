from rest_framework import serializers
from accounts.models import User
from desk.models import Ticket, Comment, History, Attachment, KBArticle

MAX_UPLOAD = 5 * 1024 * 1024


class UserSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="display_name", read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "name", "first_name", "last_name", "email", "role", "department"]


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "role", "department", "password"]

    def create(self, data):
        user = User(**{k: v for k, v in data.items() if k != "password"})
        user.set_password(data["password"])
        user.save()
        return user


class TicketListSerializer(serializers.ModelSerializer):
    requester_name = serializers.CharField(source="requester.display_name", read_only=True)
    assignee_name = serializers.SerializerMethodField()
    is_open = serializers.BooleanField(read_only=True)
    breached = serializers.BooleanField(read_only=True)

    class Meta:
        model = Ticket
        fields = ["id", "title", "type", "category", "priority", "status", "requester_name", "assignee_name",
                  "created_at", "sla_due_at", "is_open", "breached"]

    def get_assignee_name(self, t):
        return t.assignee.display_name if t.assignee else None


class CommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.display_name", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "author_name", "body", "is_internal", "created_at"]


class HistorySerializer(serializers.ModelSerializer):
    actor_name = serializers.CharField(source="actor.display_name", read_only=True)

    class Meta:
        model = History
        fields = ["id", "actor_name", "field", "old", "new", "created_at"]


class AttachmentSerializer(serializers.ModelSerializer):
    filename = serializers.CharField(read_only=True)

    class Meta:
        model = Attachment
        fields = ["id", "filename", "uploaded_at"]


class TicketDetailSerializer(TicketListSerializer):
    comments = serializers.SerializerMethodField()
    history = HistorySerializer(many=True, read_only=True)
    attachments = AttachmentSerializer(many=True, read_only=True)
    allowed_next = serializers.ListField(read_only=True)
    requester_department = serializers.CharField(source="requester.department", read_only=True)
    assignee_id = serializers.IntegerField(read_only=True)

    class Meta(TicketListSerializer.Meta):
        fields = TicketListSerializer.Meta.fields + [
            "description", "impact", "urgency", "resolved_at", "comments", "history", "attachments",
            "allowed_next", "requester_department", "assignee_id"]

    def get_comments(self, t):
        qs = t.comments.select_related("author")
        if not self.context["request"].user.is_support:
            qs = qs.filter(is_internal=False)
        return CommentSerializer(qs, many=True).data


class TicketCreateSerializer(serializers.ModelSerializer):
    attachment = serializers.FileField(required=False, write_only=True)

    class Meta:
        model = Ticket
        fields = ["title", "description", "type", "category", "impact", "urgency", "attachment"]

    def validate_attachment(self, f):
        if f.size > MAX_UPLOAD:
            raise serializers.ValidationError("File is larger than 5 MB.")
        return f


class KBSerializer(serializers.ModelSerializer):
    class Meta:
        model = KBArticle
        fields = ["id", "title", "category", "body"]
