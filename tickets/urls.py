from django.urls import path

from . import views

urlpatterns = [
    path("", views.ticket_list, name="ticket_list"),
    path("signup/", views.signup, name="signup"),
    path("demo/<str:role>/", views.demo_login, name="demo_login"),
    path("tickets/new/", views.ticket_create, name="ticket_create"),
    path("tickets/<int:pk>/", views.ticket_detail, name="ticket_detail"),
    path("tickets/<int:pk>/claim/", views.ticket_claim, name="ticket_claim"),
    path("tickets/<int:pk>/resolve/", views.ticket_resolve, name="ticket_resolve"),
]
