from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

from accounts.models import PlayerProfile
from community.models import Comment
from tournaments.models import Tournament, TournamentRegistration
from matches.models import Match


class Command(BaseCommand):
    help = 'Create CourtSide user groups and configure their permissions.'

    def handle(self, *args, **options):
        group_permissions = {
            'Players': [
                (PlayerProfile, ['view']),
                (Comment, ['add', 'view']),
                (Tournament, ['view']),
                (Match, ['view']),
                (TournamentRegistration, ['add', 'view']),
            ],
            'Organizers': [
                (Tournament, ['add', 'change', 'delete', 'view']),
                (TournamentRegistration, ['view', 'change']),
                (Match, ['view', 'change']),
                (PlayerProfile, ['view']),
            ],
        }

        for group_name, models in group_permissions.items():
            group, created = Group.objects.get_or_create(
                name=group_name
            )

            permissions = []

            for model, actions in models:
                content_type = ContentType.objects.get_for_model(model)

                for action in actions:
                    codename = f'{action}_{model._meta.model_name}'
                    permission = Permission.objects.get(
                        content_type=content_type,
                        codename=codename
                    )
                    permissions.append(permission)

            group.permissions.set(permissions)

            self.stdout.write(
                self.style.SUCCESS(
                    f'Group "{group_name}" configured successfully.'
                )
            )
