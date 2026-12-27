from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CommentForm, TicketForm
from .models import Ticket


def is_agent(user):
    return user.is_superuser or user.groups.filter(name="Agents").exists()


def visible_tickets(user):
    """Agents see every ticket. Everyone else sees only their own."""
    tickets = Ticket.objects.select_related("created_by", "assigned_to")
    return tickets if is_agent(user) else tickets.filter(created_by=user)


def signup(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("ticket_list")
    return render(request, "registration/signup.html", {"form": form})


DEMO_ACCOUNTS = {"user": "demo_user", "agent": "demo_agent"}


@require_POST
def demo_login(request, role):
    """One-click login for visitors. Never signs anyone in as staff."""
    user = User.objects.filter(
        username=DEMO_ACCOUNTS.get(role), is_staff=False, is_superuser=False
    ).first()
    if user is None:
        messages.warning(request, "The demo account is not available.")
        return redirect("login")
    login(request, user)
    return redirect("ticket_list")


def ticket_list(request):
    if not request.user.is_authenticated:
        return render(request, "home.html")
    tickets = visible_tickets(request.user)
    # Dashboard numbers, counted before the search and status filters.
    stats = tickets.aggregate(
        total=Count("id"),
        open=Count("id", filter=Q(status=Ticket.Status.OPEN)),
        in_progress=Count("id", filter=Q(status=Ticket.Status.IN_PROGRESS)),
        resolved=Count("id", filter=Q(status=Ticket.Status.RESOLVED)),
    )
    status = request.GET.get("status", "")
    query = request.GET.get("q", "")
    if status:
        tickets = tickets.filter(status=status)
    if query:
        tickets = tickets.filter(title__icontains=query)
    context = {"tickets": tickets, "statuses": Ticket.Status.choices, "status": status, "q": query, "stats": stats}
    # HTMX requests only need the table, not the whole page.
    partial = request.headers.get("HX-Request")
    return render(request, "tickets/_table.html" if partial else "tickets/list.html", context)


@login_required
def ticket_create(request):
    form = TicketForm(request.POST or None)
    if form.is_valid():
        ticket = form.save(commit=False)
        ticket.created_by = request.user
        ticket.save()
        return redirect("ticket_detail", pk=ticket.pk)
    return render(request, "tickets/create.html", {"form": form})


@login_required
def ticket_detail(request, pk):
    ticket = get_object_or_404(visible_tickets(request.user), pk=pk)
    form = CommentForm(request.POST or None)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.ticket = ticket
        comment.author = request.user
        comment.save()
        return redirect("ticket_detail", pk=pk)
    context = {"ticket": ticket, "form": form, "is_agent": is_agent(request.user)}
    return render(request, "tickets/detail.html", context)


@login_required
@require_POST
def ticket_claim(request, pk):
    if not is_agent(request.user):
        raise PermissionDenied
    # One conditional UPDATE, so two agents cannot claim the same ticket.
    claimed = Ticket.objects.filter(pk=pk, assigned_to=None, status=Ticket.Status.OPEN).update(
        assigned_to=request.user, status=Ticket.Status.IN_PROGRESS,
        picked_up_at=timezone.now(),
    )
    if not claimed:
        messages.warning(request, "This ticket is no longer available.")
    return redirect("ticket_detail", pk=pk)


@login_required
@require_POST
def ticket_resolve(request, pk):
    if not is_agent(request.user):
        raise PermissionDenied
    resolved = Ticket.objects.filter(
        pk=pk, assigned_to=request.user, status=Ticket.Status.IN_PROGRESS
    ).update(status=Ticket.Status.RESOLVED, resolved_at=timezone.now())
    if not resolved:
        messages.warning(request, "Only the assigned agent can resolve this ticket.")
    return redirect("ticket_detail", pk=pk)
