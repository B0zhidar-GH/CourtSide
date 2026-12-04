
from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase

from tournaments.models import Tournament
from matches.models import Match
from matches.services import advance_tournament
from rankings.models import RankingSeason, RankingEntry, TournamentAward
from rankings.services import award_tournament_points


User = get_user_model()


class AwardTournamentPointsTest(TestCase):

    def setUp(self):
        self.player1 = User.objects.create_user(
            username="player1",
            email="player1@example.com",
            password="testpassword123"
        )
        self.player2 = User.objects.create_user(
            username="player2",
            email="player2@example.com",
            password="testpassword123"
        )
        self.player3 = User.objects.create_user(
            username="player3",
            email="player3@example.com",
            password="testpassword123"
        )
        self.player4 = User.objects.create_user(
            username="player4",
            email="player4@example.com",
            password="testpassword123"
        )
        self.organizer = User.objects.create_user(
            username="organizer",
            email="organizer@example.com",
            password="testpassword123"
        )

        self.season = RankingSeason.objects.create(
            name="2026 Season",
            start_date=date(2026, 1, 1),
            end_date=date(2026, 12, 31)
        )

        self.tournament = Tournament.objects.create(
            name="Test Tournament",
            description="Tournament for automated tests",
            location="Test City",
            surface=Tournament.Surface.HARD,
            start_date=date(2026, 6, 1),
            end_date=date(2026, 6, 7),
            max_players=4,
            organizer=self.organizer,
            category=Tournament.Category.POINTS_250,
            status=Tournament.Status.COMPLETED
        )

        self.semi_final1 = Match.objects.create(
            tournament=self.tournament,
            player1=self.player1,
            player2=self.player2,
            round_number=1,
            status=Match.Status.SCHEDULED
        )

        self.semi_final2 = Match.objects.create(
            tournament=self.tournament,
            player1=self.player3,
            player2=self.player4,
            round_number=1,
            status=Match.Status.SCHEDULED
        )

    def complete_round_one_and_create_final(self):
        self.semi_final1.winner = self.player1
        self.semi_final1.status = Match.Status.COMPLETED
        self.semi_final1.save(update_fields=["winner", "status"])

        self.semi_final2.winner = self.player3
        self.semi_final2.status = Match.Status.COMPLETED
        self.semi_final2.save(update_fields=["winner", "status"])

        advance_tournament(self.tournament, 1)

        final_match = Match.objects.get(
            tournament=self.tournament,
            round_number=2
        )

        return final_match

    def complete_final(self, final_match):
        final_match.winner = self.player1
        final_match.status = Match.Status.COMPLETED
        final_match.save(update_fields=["winner", "status"])

    def test_round_two_is_created_automatically(self):
        final_match = self.complete_round_one_and_create_final()

        self.assertEqual(final_match.player1, self.player1)
        self.assertEqual(final_match.player2, self.player3)
        self.assertEqual(final_match.round_number, 2)
        self.assertEqual(final_match.status, Match.Status.SCHEDULED)

    def test_incomplete_round_does_not_create_next_round(self):
        self.semi_final1.winner = self.player1
        self.semi_final1.status = Match.Status.COMPLETED
        self.semi_final1.save(update_fields=["winner", "status"])

        advance_tournament(self.tournament, 1)

        self.assertFalse(
            Match.objects.filter(
                tournament=self.tournament,
                round_number=2
            ).exists()
        )

    def test_points_are_awarded_to_correct_players(self):
        final_match = self.complete_round_one_and_create_final()
        self.complete_final(final_match)

        awards = award_tournament_points(self.tournament)

        self.assertEqual(len(awards), 4)

        expected_points = {
            self.player1: 250,
            self.player3: 150,
            self.player2: 75,
            self.player4: 75,
        }

        for player, points in expected_points.items():
            award = TournamentAward.objects.get(
                tournament=self.tournament,
                player=player
            )
            self.assertEqual(award.points, points)

    def test_ranking_entries_receive_points(self):
        final_match = self.complete_round_one_and_create_final()
        self.complete_final(final_match)

        award_tournament_points(self.tournament)

        winner_entry = RankingEntry.objects.get(
            season=self.season,
            player=self.player1
        )

        self.assertEqual(winner_entry.points, 250)

    def test_points_are_not_awarded_twice(self):
        final_match = self.complete_round_one_and_create_final()
        self.complete_final(final_match)

        award_tournament_points(self.tournament)
        award_tournament_points(self.tournament)

        winner_entry = RankingEntry.objects.get(
            season=self.season,
            player=self.player1
        )

        self.assertEqual(winner_entry.points, 250)

        self.assertEqual(
            TournamentAward.objects.filter(
                tournament=self.tournament
            ).count(),
            4
        )

    def test_incomplete_tournament_cannot_receive_points(self):
        self.complete_round_one_and_create_final()

        with self.assertRaises(ValueError):
            award_tournament_points(self.tournament)

        self.assertEqual(
            TournamentAward.objects.filter(
                tournament=self.tournament
            ).count(),
            0
        )
