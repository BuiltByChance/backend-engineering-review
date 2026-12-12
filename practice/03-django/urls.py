from django.urls import path
from catalogue import views

urlpatterns = [
    path("", views.index, name="home"),
    path("books/<int:pk>/", views.show, name="book"),
]
