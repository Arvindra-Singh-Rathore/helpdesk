from django.contrib import admin

from .models import Comment, Ticket


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "category", "status", "priority", "created_by", "assigned_to")
    list_filter = ("status", "category", "priority")
    search_fields = ("title", "description")


admin.site.register(Comment)
