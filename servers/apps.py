"""
Servers app configuration
"""
from django.apps import AppConfig


class ServersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'servers'

    def ready(self):
        """Initialize default data when app is ready"""
        pass
