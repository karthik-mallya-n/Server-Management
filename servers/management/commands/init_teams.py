"""
Management command to create default teams
"""
from django.core.management.base import BaseCommand
from servers.models import Team


class Command(BaseCommand):
    help = 'Create default teams including INFRA'

    def handle(self, *args, **options):
        teams_data = [
            {'team_id': 1, 'name': 'INFRA'},
            {'team_id': 2, 'name': 'DevOps'},
            {'team_id': 3, 'name': 'Backend'},
            {'team_id': 4, 'name': 'Frontend'},
            {'team_id': 5, 'name': 'Database'},
        ]

        for team_data in teams_data:
            team, created = Team.objects.get_or_create(
                team_id=team_data['team_id'],
                defaults={'name': team_data['name']}
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created team: {team.name} (ID: {team.team_id})')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Team already exists: {team.name} (ID: {team.team_id})')
                )

        self.stdout.write(self.style.SUCCESS('Successfully initialized teams'))
