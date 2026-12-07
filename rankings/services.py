
from django.db import transaction
from django.db.models import Q, F

from matches.models import Match
from .models import RankingEntry, RankingSeason, TournamentAward
from .points import get_points




def get_overall_season(tournament):
    season = RankingSeason.objects.filter(
        name="Overall Rankings"
    ).order_by("pk").first()

    if season is None:
        return RankingSeason.objects.create(
            name="Overall Rankings",
            start_date=tournament.start_date,
            end_date=tournament.end_date,
        )

    new_start = min(season.start_date, tournament.start_date)
    new_end = max(season.end_date, tournament.end_date)

    if new_start != season.start_date or new_end != season.end_date:
        season.start_date = new_start
        season.end_date = new_end
        season.save(update_fields=["start_date", "end_date"])

    return season

@transaction.atomic
def update_season_statistics(season):

    season_matches = Match.objects.filter(
        tournament__start_date__gte=season.start_date,
        tournament__end_date__lte=season.end_date,
        status=Match.Status.COMPLETED,
    )

    player_ids = (
        set(season_matches.values_list("player1_id", flat=True))
        | set(season_matches.values_list("player2_id", flat=True))
    )

    player_ids.discard(None)

    for player_id in player_ids:
        RankingEntry.objects.get_or_create(
            season=season,
            player_id=player_id,
        )

    entries = RankingEntry.objects.filter(season=season)

    for entry in entries:
        player_matches = season_matches.filter(
            Q(player1=entry.player) | Q(player2=entry.player)
        )

        matches_played = player_matches.count()
        wins = player_matches.filter(winner=entry.player).count()

        entry.matches_played = matches_played
        entry.wins = wins

        entry.save(update_fields=["matches_played", "wins"])

    return entries


@transaction.atomic
def award_tournament_points(tournament):

    matches = list(
        Match.objects.select_for_update()
        .filter(tournament=tournament)
        .order_by("round_number", "pk")
    )

    if not matches:
        raise ValueError("This tournament has no matches.")

    for match in matches:

        if match.status != Match.Status.COMPLETED:
            raise ValueError("All matches must be completed first!")

        if not match.player1 or not match.player2 or not match.winner:
            raise ValueError(
                "Every completed match must have two players and a winner!"
            )

        if match.winner_id not in (
            match.player1_id,
            match.player2_id,
        ):
            raise ValueError(
                "A match winner must be one of its two participants!"
            )

    season = get_overall_season(tournament)

    rounds = {}

    for match in matches:
        rounds.setdefault(match.round_number, []).append(match)

    final_round = max(rounds)

    if len(rounds[final_round]) != 1:
        raise ValueError(
            "The final round must contain exactly one final match!"
        )

    champion_match = rounds[final_round][0]
    champion = champion_match.winner

    runner_up = (
        champion_match.player2
        if champion_match.winner_id == champion_match.player1_id
        else champion_match.player1
    )

    positions = {
        champion.pk: 1,
        runner_up.pk: 2,
    }

    for round_number, round_matches in rounds.items():

        if round_number == final_round:
            continue

        if round_number == final_round - 1:
            position = 3

        elif round_number == final_round - 2:
            position = 4

        else:
            position = 5

        for match in round_matches:

            loser = (
                match.player2
                if match.winner_id == match.player1_id
                else match.player1
            )

            positions[loser.pk] = position

    awarded = []

    for player_id, position in positions.items():

        points = get_points(tournament.category, position)

        award, created = TournamentAward.objects.get_or_create(
            tournament=tournament,
            player_id=player_id,
            defaults={
                "season": season,
                "position": position,
                "points": points,
            },
        )

        if created:
            entry, _ = RankingEntry.objects.get_or_create(
                season=season,
                player_id=player_id,
            )

            RankingEntry.objects.filter(pk=entry.pk).update(
                points=F("points") + points
            )

        awarded.append(award)

    update_season_statistics(season)

    return awarded
