from tkinter.constants import CASCADE

from django.conf import settings
from django.db import models


class RankingSeason(models.Model):

    name = models.CharField(max_length=50)
    start_date = models.DateField()
    end_date = models.DateField()

    players = models.ManyToManyField(settings.AUTH_USER_MODEL, through="RankingEntry", related_name="ranking_seasons")

    def __str__(self):
        return self.name


class RankingEntry(models.Model):

    @property
    def losses(self):
        return self.matches_played - self.wins

    @property
    def win_percentage(self):

        if self.matches_played == 0:
            return 0

        return round((self.wins / self.matches_played) * 100, 1)

    season = models.ForeignKey(RankingSeason, on_delete=models.CASCADE, related_name="entries")

    player = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ranking_entries",)

    points = models.PositiveIntegerField(default=0)
    matches_played = models.PositiveIntegerField(default=0)
    wins = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-points"]

        constraints = [models.UniqueConstraint(fields=["season", "player"], name="unique_player_ranking_per_season")]

    def __str__(self):
        return f"{self.player} - {self.points} points"

class TournamentAward(models.Model):

    season = models.ForeignKey(RankingSeason, on_delete=models.CASCADE, related_name='awards')
    tournament = models.ForeignKey('tournaments.Tournament', on_delete=models.CASCADE, related_name='ranking_awards')
    player = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tournament_awards')

    points = models.PositiveIntegerField()
    position = models.PositiveIntegerField()

    class Meta:

        constraints = [
            models.UniqueConstraint(fields=['tournament', 'player'], name='unique_tournament_award_per_player')
        ]

    def __str__(self):
        return f'{self.player} - {self.points} points'