"""
URL patterns for servers app
"""
from django.urls import path
from . import views

urlpatterns = [
    path('sync', views.sync_servers, name='sync-servers'),
    path('update', views.update_server, name='update-server'),
]
