import csv
from collections import Counter

from django.contrib.auth import authenticate
from django.db import transaction
from django.db.models import Q
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status as http
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, authentication_classes, permission_classes, throttle_classes
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.decorators import parser_classes
from rest_framework.permissions import AllowAny, BasePermission
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from accounts.models import User
from desk import services as svc
from desk.models import Ticket, Comment, Attachment, KBArticle
from . import serializers as S


class IsSupport(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.is_support)


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.role == "admin")


def visible_tickets(user):
    qs = Ticket.objects.select_related("requester", "assignee")
    return qs if user.is_support else qs.filter(requester=user)


def get_ticket(user, pk):
    return get_object_or_404(visible_tickets(user), pk=pk)


# ---------- auth ----------
class LoginThrottle(ScopedRateThrottle):
    scope = "login"


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
@throttle_classes([LoginThrottle])
def login(request):
    user = authenticate(username=request.data.get("username", ""), password=request.data.get("password", ""))
    if not user:
        return Response({"detail": "Username or password is incorrect."}, status=400)
    token, _ = Token.objects.get_or_create(user=user)
    return Response({"token": token.key, "user": S.UserSerializer(user).data})


@api_view(["POST"])
def logout(request):
    Token.objects.filter(user=request.user).delete()
    return Response(status=204)


@api_view(["GET"])
def me(request):
    return Response(S.UserSerializer(request.user).data)


# ---------- dashboard ----------
@api_view(["GET"])
def dashboard(request):
    tickets = list(visible_tickets(request.user))
    open_t = [t for t in tickets if t.is_open]
    by_status, by_priority = Counter(t.status for t in tickets), Counter(t.priority for t in open_t)
    mine = [t for t in open_t if t.assignee_id == request.user.id] if request.user.is_support else open_t
    return Response({
        "stats": {"open": len(open_t), "breached": sum(t.breached for t in open_t),
                  "unassigned": sum(1 for t in open_t if not t.assignee_id), "resolved": len(tickets) - len(open_t)},
        "by_status": [{"label": s, "count": by_status.get(s, 0)} for s in svc.STATUSES],
        "by_priority": [{"label": p, "count": by_priority.get(p, 0)} for p in ["P1", "P2", "P3", "P4"]],
        "mine": S.TicketListSerializer(mine[:8], many=True).data,
    })


# ---------- tickets ----------
@api_view(["GET", "POST"])
@parser_classes([JSONParser, MultiPartParser, FormParser])
def tickets(request):
    if request.method == "GET":
        g, qs = request.query_params, visible_tickets(request.user)
        if g.get("status"):
            qs = qs.filter(status=g["status"])
        if g.get("priority"):
            qs = qs.filter(priority=g["priority"])
        if g.get("mine") and request.user.is_support:
            qs = qs.filter(assignee=request.user)
        if g.get("q"):
            qs = qs.filter(Q(title__icontains=g["q"]) | Q(description__icontains=g["q"]))
        return Response(S.TicketListSerializer(qs, many=True).data)

    ser = S.TicketCreateSerializer(data=request.data)
    ser.is_valid(raise_exception=True)
    with transaction.atomic():
        attachment = ser.validated_data.pop("attachment", None)
        t = ser.save(requester=request.user)
        svc.log(t, request.user, "created", None, "New")
        agent = svc.pick_agent()
        if agent:
            t.assignee, t.status = agent, "Assigned"
            t.save()
            svc.log(t, request.user, "assignee", None, agent.display_name)
            svc.log(t, request.user, "status", "New", "Assigned")
        if attachment:
            Attachment.objects.create(ticket=t, file=attachment, uploaded_by=request.user)
    return Response(S.TicketDetailSerializer(t, context={"request": request}).data, status=201)


@api_view(["GET"])
def ticket_detail(request, pk):
    t = get_ticket(request.user, pk)
    return Response(S.TicketDetailSerializer(t, context={"request": request}).data)


@api_view(["POST"])
def add_comment(request, pk):
    t = get_ticket(request.user, pk)
    body = (request.data.get("body") or "").strip()
    if not body:
        return Response({"detail": "Reply cannot be empty."}, status=400)
    internal = bool(request.data.get("is_internal")) and request.user.is_support
    Comment.objects.create(ticket=t, author=request.user, body=body, is_internal=internal)
    t.save(update_fields=["updated_at"])
    return Response(S.TicketDetailSerializer(t, context={"request": request}).data, status=201)


@api_view(["POST"])
@permission_classes([IsSupport])
def update_ticket(request, pk):
    t = get_ticket(request.user, pk)
    new_status, assignee_id = request.data.get("status") or "", request.data.get("assignee_id") or ""
    if assignee_id and int(assignee_id) != (t.assignee_id or 0):
        new = get_object_or_404(User, pk=assignee_id, role__in=["agent", "admin"])
        svc.log(t, request.user, "assignee", t.assignee.display_name if t.assignee else None, new.display_name)
        t.assignee = new
    if new_status and new_status != t.status:
        if new_status not in t.allowed_next:
            return Response({"detail": f"Cannot move a {t.status} ticket to {new_status}."}, status=400)
        svc.log(t, request.user, "status", t.status, new_status)
        t.status = new_status
        if new_status == "Resolved":
            t.resolved_at = timezone.now()
        elif new_status == "In Progress":
            t.resolved_at = None
    t.save()
    return Response(S.TicketDetailSerializer(t, context={"request": request}).data)


@api_view(["GET"])
def download_attachment(request, pk):
    att = get_object_or_404(Attachment, pk=pk)
    get_ticket(request.user, att.ticket_id)
    try:
        return FileResponse(att.file.open("rb"), as_attachment=True, filename=att.filename)
    except FileNotFoundError:
        raise Http404


@api_view(["GET"])
@permission_classes([IsSupport])
def export_csv(request):
    resp = HttpResponse(content_type="text/csv")
    resp["Content-Disposition"] = 'attachment; filename="tickets.csv"'
    w = csv.writer(resp)
    w.writerow(["id", "title", "type", "category", "priority", "status", "requester", "assignee",
                "created_at", "sla_due_at", "resolved_at", "sla_breached"])
    for t in Ticket.objects.select_related("requester", "assignee").order_by("id"):
        w.writerow([t.id, t.title, t.type, t.category, t.priority, t.status, t.requester.display_name,
                    t.assignee.display_name if t.assignee else "", t.created_at, t.sla_due_at,
                    t.resolved_at, t.breached])
    return resp


@api_view(["GET"])
@permission_classes([IsSupport])
def agents(request):
    return Response(S.UserSerializer(User.objects.filter(role__in=["agent", "admin"], is_active=True), many=True).data)


# ---------- knowledge base ----------
@api_view(["GET", "POST"])
def kb(request):
    if request.method == "POST":
        if not request.user.is_support:
            return Response({"detail": "Agents and admins only."}, status=403)
        ser = S.KBSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=201)
    q = request.query_params.get("q", "")
    return Response(S.KBSerializer(svc.kb_search(q) if q else KBArticle.objects.all(), many=True).data)


@api_view(["GET"])
def kb_suggest(request):
    return Response(S.KBSerializer(svc.kb_search(request.query_params.get("title", ""), 3), many=True).data)


# ---------- users (admin) ----------
@api_view(["GET", "POST"])
@permission_classes([IsAdminRole])
def users(request):
    if request.method == "POST":
        ser = S.UserCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        return Response(S.UserSerializer(ser.save()).data, status=201)
    return Response(S.UserSerializer(User.objects.order_by("id"), many=True).data)


@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def health(request):
    return Response({"status": "ok"})
