from django import forms

from .models import Comment, Ticket


class TicketForm(forms.ModelForm):
    category = forms.ChoiceField(
        choices=[("", "Auto (AI suggests)")] + Ticket.Category.choices, required=False
    )
    priority = forms.ChoiceField(
        choices=[("", "Auto (AI suggests)")] + Ticket.Priority.choices, required=False
    )

    class Meta:
        model = Ticket
        fields = ["title", "description", "category", "priority"]


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["body"]
        labels = {"body": "Reply"}
        widgets = {"body": forms.Textarea(attrs={"rows": 3})}
