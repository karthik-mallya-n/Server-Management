"""
Django models for Server Management System
"""
from django.db import models
from django.utils import timezone


class VendorChoices(models.TextChoices):
    """Enum for cloud vendors"""
    AWS = 'AWS', 'Amazon Web Services'
    AZURE = 'AZURE', 'Microsoft Azure'
    GCP = 'GCP', 'Google Cloud Platform'


class EnvironmentChoices(models.TextChoices):
    """Enum for server environments"""
    PRODUCTION = 'PRODUCTION', 'Production'
    STAGING = 'STAGING', 'Staging'


class Team(models.Model):
    """Master Team table for server assignment"""
    team_id = models.IntegerField()
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'teams'
        ordering = ['name']

    def __str__(self):
        return self.name


class Server(models.Model):
    """Server model matching vendor API schema"""
    # Fields from Vendor API
    server_id = models.CharField(max_length=50, unique=True, db_index=True)  # External ID from vendor
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=100)
    rack_id = models.CharField(max_length=50)
    rack_name = models.CharField(max_length=255)
    ip_address = models.CharField(max_length=50)
    region = models.CharField(max_length=100)
    tag = models.CharField(max_length=100)
    cpu = models.IntegerField()
    memory = models.IntegerField(help_text="Memory in GB")
    storage = models.IntegerField(help_text="Storage in GB")
    created_date = models.DateTimeField()
    updated_date = models.DateTimeField()
    engaged_upto = models.DateTimeField(null=True, blank=True)

    # Additional fields for internal management
    vendor = models.CharField(
        max_length=50,
        choices=VendorChoices.choices,
        default=VendorChoices.AWS
    )
    environment = models.CharField(
        max_length=50,
        choices=EnvironmentChoices.choices,
        default=EnvironmentChoices.PRODUCTION
    )
    team = models.ForeignKey(
        Team,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='servers',
        db_column='team_id',
        help_text="Reference to team_id in teams table"
    )

    # Metadata
    synced_at = models.DateTimeField(auto_now=True)
    internal_created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'servers'
        ordering = ['-created_date']
        indexes = [
            models.Index(fields=['server_id']),
            models.Index(fields=['vendor']),
            models.Index(fields=['environment']),
            models.Index(fields=['region']),
        ]

    def __str__(self):
        return f"{self.name} ({self.server_id})"

    @property
    def status(self):
        """Determine server status based on engagement date"""
        if self.engaged_upto:
            if self.engaged_upto > timezone.now():
                return 'active'
            else:
                return 'expired'
        return 'active'
