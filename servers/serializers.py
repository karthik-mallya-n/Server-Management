"""
Serializers for Server Management System
"""
from rest_framework import serializers
from .models import Server, Team


class TeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ['id', 'name', 'description']


class ServerSerializer(serializers.ModelSerializer):
    team_name = serializers.CharField(source='team.name', read_only=True, allow_null=True)
    status = serializers.ReadOnlyField()

    class Meta:
        model = Server
        fields = [
            'id', 'server_id', 'name', 'type', 'rack_id', 'rack_name',
            'ip_address', 'region', 'tag', 'cpu', 'memory', 'storage',
            'created_date', 'updated_date', 'engaged_upto',
            'vendor', 'environment', 'team', 'team_name', 'status',
            'synced_at'
        ]
        read_only_fields = ['synced_at']


class ServerUpdateSerializer(serializers.Serializer):
    """Serializer for server update endpoint"""
    server_id = serializers.IntegerField(required=True)
    vendor_name = serializers.CharField(required=True, max_length=50)
    team_name = serializers.CharField(required=False, allow_blank=True, max_length=100)
    environment = serializers.CharField(required=False, allow_blank=True, max_length=50)
    tag = serializers.CharField(required=False, allow_blank=True, max_length=100)

    def validate_vendor_name(self, value):
        """Validate vendor name against choices"""
        from .models import VendorChoices
        valid_vendors = [choice[0] for choice in VendorChoices.choices]
        if value.upper() not in valid_vendors:
            raise serializers.ValidationError(
                f"Invalid vendor. Must be one of: {', '.join(valid_vendors)}"
            )
        return value.upper()

    def validate_environment(self, value):
        """Validate environment against choices"""
        if not value:
            return value
        from .models import EnvironmentChoices
        valid_environments = [choice[0] for choice in EnvironmentChoices.choices]
        if value.upper() not in valid_environments:
            raise serializers.ValidationError(
                f"Invalid environment. Must be one of: {', '.join(valid_environments)}"
            )
        return value.upper()
