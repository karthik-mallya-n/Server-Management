"""
Views for Server Management System
"""
import requests
from datetime import datetime
from django.conf import settings
from django.db import transaction
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Server, Team
from .serializers import ServerUpdateSerializer
import logging

logger = logging.getLogger(__name__)


@api_view(['POST'])
def sync_servers(request):
    """
    Synchronize servers from vendor API
    
    Flow:
    1. Fetch all servers from vendor API
    2. Compare with database
    3. Create new servers
    4. Update existing servers
    5. Delete servers not in vendor API
    """
    try:
        # Fetch data from vendor API
        vendor_url = f"{settings.VENDOR_API_URL}/external/servers"
        logger.info(f"Fetching servers from vendor API: {vendor_url}")
        
        try:
            response = requests.get(vendor_url, timeout=30)
            response.raise_for_status()
            vendor_servers = response.json()
        except requests.RequestException as e:
            logger.error(f"Failed to fetch from vendor API: {str(e)}")
            return Response({
                "error": "VendorAPIError",
                "message": f"Failed to connect to vendor API: {str(e)}"
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        # Get or create default INFRA team
        infra_team, _ = Team.objects.get_or_create(
            team_id=1,
            defaults={'name': 'INFRA'}
        )

        stats = {
            'created': 0,
            'updated': 0,
            'deleted': 0
        }

        # Get all existing server IDs
        existing_server_ids = set(
            Server.objects.values_list('server_id', flat=True)
        )
        vendor_server_ids = set()

        # Process vendor servers
        with transaction.atomic():
            for vendor_server in vendor_servers:
                server_id = vendor_server.get('id')
                vendor_server_ids.add(server_id)

                # Parse dates
                created_date = datetime.fromisoformat(
                    vendor_server['created_date'].replace('Z', '+00:00')
                )
                updated_date = datetime.fromisoformat(
                    vendor_server['updated_date'].replace('Z', '+00:00')
                )
                engaged_upto = None
                if vendor_server.get('engaged_upto'):
                    engaged_upto = datetime.fromisoformat(
                        vendor_server['engaged_upto'].replace('Z', '+00:00')
                    )

                # Prepare server data
                server_data = {
                    'name': vendor_server['name'],
                    'type': vendor_server['type'],
                    'rack_id': vendor_server['rack_id'],
                    'rack_name': vendor_server['rack_name'],
                    'ip_address': vendor_server['ip_address'],
                    'region': vendor_server['region'],
                    'tag': vendor_server['tag'],
                    'cpu': vendor_server['cpu'],
                    'memory': vendor_server['memory'],
                    'storage': vendor_server['storage'],
                    'created_date': created_date,
                    'updated_date': updated_date,
                    'engaged_upto': engaged_upto,
                }

                # Create or update server
                server, created = Server.objects.update_or_create(
                    server_id=server_id,
                    defaults={
                        **server_data,
                        'team': infra_team
                    }
                )

                if created:
                    stats['created'] += 1
                    logger.info(f"Created server: {server_id}")
                else:
                    stats['updated'] += 1
                    logger.info(f"Updated server: {server_id}")

            # Delete servers not in vendor API
            servers_to_delete = existing_server_ids - vendor_server_ids
            if servers_to_delete:
                deleted_count = Server.objects.filter(
                    server_id__in=servers_to_delete
                ).delete()[0]
                stats['deleted'] = deleted_count
                logger.info(f"Deleted {deleted_count} servers")

        return Response({
            "status": "success",
            "message": "Synchronization completed successfully",
            "created": stats['created'],
            "updated": stats['updated'],
            "deleted": stats['deleted']
        }, status=status.HTTP_200_OK)

    except Exception as e:
        logger.exception("Error during synchronization")
        return Response({
            "error": "InternalServerError",
            "message": f"An unexpected error occurred during synchronization: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PUT'])
def update_server(request):
    """
    Update server information
    
    Required: server_id, vendor_name
    Optional: team_name, environment, tag
    """
    serializer = ServerUpdateSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response({
            "error": "ValidationError",
            "message": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

    validated_data = serializer.validated_data
    server_id = validated_data['server_id']

    try:
        # Get server by primary key
        server = Server.objects.get(pk=server_id)
    except Server.DoesNotExist:
        return Response({
            "error": "NotFoundError",
            "message": f"Server with id {server_id} was not found"
        }, status=status.HTTP_404_NOT_FOUND)

    # Validate that vendor matches existing server vendor
    if server.vendor != validated_data['vendor_name']:
        return Response({
            "error": "ValidationError",
            "message": f"Vendor mismatch. Server {server_id} belongs to vendor '{server.vendor}', but '{validated_data['vendor_name']}' was provided. Vendor cannot be changed."
        }, status=status.HTTP_400_BAD_REQUEST)

    try:
        with transaction.atomic():

            # Update team if provided
            if validated_data.get('team_name'):
                team, _ = Team.objects.get_or_create(
                    team_id=validated_data['team_name'],
                    defaults={'name': validated_data['team_name']}
                )
                server.team = team

            # Update environment if provided
            if validated_data.get('environment'):
                server.environment = validated_data['environment']

            # Update tag if provided
            if validated_data.get('tag'):
                server.tag = validated_data['tag']

            server.save()

        return Response({
            "message": f"server with id {server_id} updated successfully"
        }, status=status.HTTP_200_OK)

    except Exception as e:
        logger.exception("Error updating server")
        return Response({
            "error": "InternalServerError",
            "message": f"An unexpected error occurred while updating the server: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
