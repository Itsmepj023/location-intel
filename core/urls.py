from django.urls import path
from core.views import home, health_check

urlpatterns = [
    path('', home, name='home'),
    path('health/', health_check, name='health'),
]