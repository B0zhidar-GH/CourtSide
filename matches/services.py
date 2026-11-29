from django.db import transaction

from .models import Match

@transaction.atomic
def advance_tournament(tournament, round_number):

    current_round = list(Match.objects.select_for_update()
                         .filter(tournament=tournament, round_number = round_number).order_by('pk'))

    if not current_round:
        return

    if any(match.status != Match.Status.COMPLETED for match in current_round):
        return


    next_round_number = round_number + 1

    if Match.objects.filter(tournament=tournament, round_number=next_round_number).exists():
        return


    winners = [match.winner for match in current_round]

    if any(winner is None for winner in winners):
        return

    if len(winners) == 1:
        return

    if len(winners) % 2 != 0:
        return

    for index in range(0, len(winners), 2):

        Match.objects.filter(tournament=tournament, player1=winners[index],
                             player2=winners[index + 1], round_number=next_round_number)