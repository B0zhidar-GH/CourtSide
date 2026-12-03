from rest_framework import serializers
from .models import Tournament

class TournamentSerializer(serializers.ModelSerializer):

    class Meta:

        model = Tournament
        fields = [
            'id',
            'name',
            'description',
            'location',
            'surface',
            'start_date',
            'end_date',
            'max_players',
            'organizer',
            'status',
            'category',
            'created_at'
        ]

        read_only_fields = [
            'id',
            'organizer',
            'created_at'
        ]