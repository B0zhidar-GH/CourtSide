
from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Q

from matches.models import Match, MatchSet
from tournaments.models import TournamentRegistration


class MatchForm(forms.ModelForm):

    class Meta:
        model = Match
        fields = [
            "player1",
            "player2",
            "round_number",
            "scheduled_at",
        ]

        widgets = {
            "scheduled_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"}
            ),
        }

    def __init__(self, *args, tournament=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.tournament = tournament

        self.fields["player1"].required = True
        self.fields["player2"].required = True

        if tournament is not None:
            approved_player_ids = (
                TournamentRegistration.objects
                .filter(
                    tournament=tournament,
                    status=TournamentRegistration.Status.APPROVED,
                    player__is_active=True,
                )
                .values_list("player_id", flat=True)
            )

            player_model = Match._meta.get_field(
                "player1"
            ).remote_field.model

            self.fields["player1"].queryset = (
                player_model.objects.filter(
                    pk__in=approved_player_ids,
                    is_active=True,
                )
            )

            self.fields["player2"].queryset = (
                player_model.objects.filter(
                    pk__in=approved_player_ids,
                    is_active=True,
                )
            )

    def clean(self):
        cleaned_data = super().clean()

        player1 = cleaned_data.get("player1")
        player2 = cleaned_data.get("player2")
        round_number = cleaned_data.get("round_number")

        if player1 and player2 and player1 == player2:
            self.add_error(
                "player2",
                "A player cannot play against themselves.",
            )

        if self.tournament and round_number and player1 and player2:
            existing_matches = Match.objects.filter(
                tournament=self.tournament,
                round_number=round_number,
            ).exclude(pk=self.instance.pk)

            for player in [player1, player2]:
                already_scheduled = existing_matches.filter(
                    Q(player1=player) | Q(player2=player)
                ).exists()

                if already_scheduled:
                    raise ValidationError(
                        f"{player.username} already has a match "
                        f"in Round {round_number}."
                    )

        if round_number and round_number != 1:

            self.add_error('round_number', 'Only Round 1 matches are scheduled manually!')

        return cleaned_data







class MatchUpdateForm(forms.ModelForm):

    class Meta:
        model = Match

        fields = [
            "player1",
            "player2",
            "scheduled_at",
        ]

        widgets = {
            "scheduled_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"}
            ),
        }

    def __init__(self, *args, tournament=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.tournament = tournament

        if tournament is not None:
            approved_player_ids = (
                TournamentRegistration.objects
                .filter(
                    tournament=tournament,
                    status=TournamentRegistration.Status.APPROVED,
                    player__is_active=True,
                )
                .values_list("player_id", flat=True)
            )

            player_model = Match._meta.get_field(
                "player1"
            ).remote_field.model

            self.fields["player1"].queryset = (
                player_model.objects.filter(
                    pk__in=approved_player_ids,
                    is_active=True,
                )
            )

            self.fields["player2"].queryset = (
                player_model.objects.filter(
                    pk__in=approved_player_ids,
                    is_active=True,
                )
            )

    def clean(self):
        cleaned_data = super().clean()

        player1 = cleaned_data.get("player1")
        player2 = cleaned_data.get("player2")

        if player1 and player2 and player1 == player2:
            self.add_error(
                "player2",
                "A player cannot play against themselves."
            )

        if self.tournament and player1 and player2:
            existing_matches = Match.objects.filter(
                tournament=self.tournament,
                round_number=self.instance.round_number,
            ).exclude(pk=self.instance.pk)

            for player in [player1, player2]:
                if existing_matches.filter(
                    Q(player1=player) | Q(player2=player)
                ).exists():
                    raise ValidationError(
                        f"{player.username} already has a match "
                        f"in this round."
                    )

        return cleaned_data












class MatchResultForm(forms.Form):

    def __init__(self, *args, match=None, **kwargs):
        super().__init__(*args, **kwargs)

        if match is not None:
            player1_name = (
                    match.player1.get_full_name().strip()
                    or match.player1.username
            )
            player2_name = (
                    match.player2.get_full_name().strip()
                    or match.player2.username
            )

            self.fields['player1'] = forms.CharField(
                label='Player 1',
                initial=player1_name,
                disabled=True,
                required=False,
            )

            self.fields['player2'] = forms.CharField(
                label='Player 2',
                initial=player2_name,
                disabled=True,
                required=False,
            )

            self.order_fields([
                'player1',
                'player2',
                'set1_player1',
                'set1_player2',
                'set2_player1',
                'set2_player2',
                'set3_player1',
                'set3_player2',
            ])

            for number in range(1, 4):
                self.fields[f'set{number}_player1'].label = (
                    f"Set {number} - {player1_name}'s games"
                )
                self.fields[f'set{number}_player2'].label = (
                    f"Set {number} - {player2_name}'s games"
                )

    set1_player1 = forms.IntegerField(
        min_value=0,
        label="Set 1 — Player 1 games",
    )
    set1_player2 = forms.IntegerField(
        min_value=0,
        label="Set 1 — Player 2 games",
    )

    set2_player1 = forms.IntegerField(
        min_value=0,
        label="Set 2 — Player 1 games",
    )
    set2_player2 = forms.IntegerField(
        min_value=0,
        label="Set 2 — Player 2 games",
    )

    set3_player1 = forms.IntegerField(
        min_value=0,
        required=False,
        label="Set 3 — Player 1 games",
    )
    set3_player2 = forms.IntegerField(
        min_value=0,
        required=False,
        label="Set 3 — Player 2 games",
    )

    @staticmethod
    def valid_set_score(player1_games, player2_games):

        winner_games = max(player1_games, player2_games)
        loser_games = min(player1_games, player2_games)

        if winner_games == 6 and loser_games <= 4:
            return True

        if winner_games == 7 and loser_games in (5, 6):
            return True

        return False

    def clean(self):
        cleaned_data = super().clean()

        '''print("\n--- MATCH RESULT DEBUG ---")
        print("Raw POST data:", self.data)
        print("Set 1:", cleaned_data.get("set1_player1"), cleaned_data.get("set1_player2"))
        print("Set 2:", cleaned_data.get("set2_player1"), cleaned_data.get("set2_player2"))
        print("Set 3:", cleaned_data.get("set3_player1"), cleaned_data.get("set3_player2"))'''

        set1 = (
            cleaned_data.get("set1_player1"),
            cleaned_data.get("set1_player2"),
        )
        set2 = (
            cleaned_data.get("set2_player1"),
            cleaned_data.get("set2_player2"),
        )
        set3 = (
            cleaned_data.get("set3_player1"),
            cleaned_data.get("set3_player2"),
        )

        if any(score is None for score in set1 + set2):
            return cleaned_data

        if (set3[0] is None) != (set3[1] is None):
            raise ValidationError(
                "Enter both third-set scores, or leave both blank."
            )

        scores = [set1, set2]

        if set3[0] is not None:
            scores.append(set3)

        sets_won_player1 = 0
        sets_won_player2 = 0

        for set_number, (player1_games, player2_games) in enumerate(
                scores,
                start=1,
        ):
            if player1_games == player2_games:
                raise ValidationError(
                    f"Set {set_number} cannot end in a tie."
                )

            if not self.valid_set_score(player1_games, player2_games):
                raise ValidationError(
                    f"Set {set_number} has an invalid tennis score."
                )

            if player1_games > player2_games:
                sets_won_player1 += 1
            else:
                sets_won_player2 += 1

            #print("SET COUNTS:", sets_won_player1, sets_won_player2)

        #print("BEFORE THIRD-SET CHECK:", scores)

        if sets_won_player1 == 1 and sets_won_player2 == 1:
            if len(scores) != 3:
                raise ValidationError(
                    "The match is tied at one set each. "
                    "Enter the third set."
                )

        '''if (
                sets_won_player1 == 2 or sets_won_player2 == 2
        ) and len(scores) == 2:
            pass'''

        if sets_won_player1 == 2 and sets_won_player2 == 0:
            if len(scores) == 3:
                raise ValidationError(
                    "The third set is not needed. Player 1 already won 2 sets."
                )

        if sets_won_player2 == 2 and sets_won_player1 == 0:
            if len(scores) == 3:
                raise ValidationError(
                    "The third set is not needed. Player 2 already won 2 sets."
                )

        if sets_won_player1 < 2 and sets_won_player2 < 2:
            raise ValidationError(
                "The match must have a winner who wins two sets."
            )

        cleaned_data["set_scores"] = scores
        cleaned_data["winner_number"] = (
            1 if sets_won_player1 == 2 else 2
        )

        '''print("SCORES:", scores)
        print("PLAYER 1 SETS WON:", sets_won_player1)
        print("PLAYER 2 SETS WON:", sets_won_player2)
        print("NUMBER OF SETS:", len(scores))'''

        return cleaned_data

    def save_result(self, match):
        scores = self.cleaned_data["set_scores"]

        winner_number = self.cleaned_data["winner_number"]

        winner = (
            match.player1
            if winner_number == 1
            else match.player2
        )

        MatchSet.objects.filter(match=match).delete()

        for set_number, (player1_games, player2_games) in enumerate(
            scores,
            start=1,
        ):
            MatchSet.objects.create(
                match=match,
                set_number=set_number,
                player1_games=player1_games,
                player2_games=player2_games,
            )

        match.winner = winner
        match.status = Match.Status.COMPLETED
        match.save(update_fields=["winner", "status"])

        return match
