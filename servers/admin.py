"""
Admin configuration for servers app
"""
from django.contrib import admin
from .models import Team, Server


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['team_id','name', 'created_at', 'updated_at']
    search_fields = ['team_id','name', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Server)
class ServerAdmin(admin.ModelAdmin):
    list_display = [
        'server_id', 'name', 'type', 'vendor', 'environment', 
        'team', 'region', 'status', 'synced_at'
    ]
    list_filter = ['vendor', 'environment', 'type', 'region', 'team']
    search_fields = ['server_id', 'name', 'ip_address']
    readonly_fields = ['synced_at', 'internal_created_at']
    
    fieldsets = (
        ('Vendor Information', {
            'fields': ('server_id', 'name', 'type', 'rack_id', 'rack_name')
        }),
        ('Network', {
            'fields': ('ip_address', 'region')
        }),
        ('Hardware', {
            'fields': ('cpu', 'memory', 'storage')
        }),
        ('Management', {
            'fields': ('vendor', 'environment', 'team', 'tag')
        }),
        ('Dates', {
            'fields': ('created_date', 'updated_date', 'engaged_upto', 
                      'synced_at', 'internal_created_at')
        }),
    )
