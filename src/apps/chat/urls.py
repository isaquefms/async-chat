from django.urls import path

from . import views

app_name = "chat"

urlpatterns = [
    path("", views.home, name="home"),
    path("stream/", views.stream, name="stream"),
    path("rooms/", views.rooms_index, name="rooms"),
    path("rooms/<slug:slug>/", views.room_detail, name="room"),
]
