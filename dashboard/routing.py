# routing.py
from django.urls import path
from . import consumers

websocket_urlpatterns = [
    path('ws/study-room/<room_name>/', consumers.StudyRoomConsumer.as_asgi()),
]
