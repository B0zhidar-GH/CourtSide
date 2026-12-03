from mimetypes import inited
from multiprocessing import context

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import CreateView, ListView, FormView, UpdateView
from django.urls import reverse
from pip._internal.utils import retry

import community
from tournaments.models import Tournament
from .forms import MatchForm, MatchResultForm, MatchUpdateForm
from .models import Match, MatchSet
from .services import advance_tournament
from rankings.services import award_tournament_points
from community.forms import CommentForm

# Create your views here.

class MatchCreateView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    CreateView
):
    model = Match
    form_class = MatchForm
    template_name = "matches/match_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.tournament = get_object_or_404(
            Tournament,
            pk=kwargs["pk"]
        )

        return super().dispatch(request, *args, **kwargs)

    def test_func(self):
        return self.tournament.organizer == self.request.user

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["tournament"] = self.tournament
        return kwargs

    def form_valid(self, form):
        self.object = form.save(commit=False)
        self.object.tournament = self.tournament
        self.object.save()

        return redirect(
            "tournament-matches",
            pk=self.tournament.pk
        )

class TournamentMatchesView(ListView):

    model = Match
    template_name = 'matches/tournament_matches.html'
    context_object_name = 'matches'

    def dispatch(self, request, *args, **kwargs):

        self.tournament = get_object_or_404(Tournament, pk=kwargs['pk'])

        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):

        return (Match.objects.filter(tournament=self.tournament).select_related('player1', 'player2')
                .prefetch_related('sets').order_by('round_number', 'scheduled_at', 'pk'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tournament'] = self.tournament

        context['comment_form'] = CommentForm()

        return context

class MatchResultView(LoginRequiredMixin, FormView):
    form_class = MatchResultForm
    template_name = "matches/match_result_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.match = get_object_or_404(
            Match.objects.select_related(
                "player1",
                "player2",
                "tournament__organizer",
            ),
            pk=kwargs["match_pk"],
        )

        allowed_users = [
            self.match.player1,
            self.match.player2,
            self.match.tournament.organizer,
        ]

        if request.user not in allowed_users:
            raise PermissionDenied(
                "Only the players in this match or the tournament "
                "organizer can submit its result."
            )

        if self.match.status == Match.Status.COMPLETED:
            raise PermissionDenied(
                "This match has already been completed."
            )

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["match"] = self.match
        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["match"] = self.match
        return kwargs

    def form_valid(self, form):
        with transaction.atomic():
            self.match = Match.objects.select_for_update().get(
                pk=self.match.pk
            )

            if self.match.status == Match.Status.COMPLETED:
                raise PermissionDenied(
                    "This match has already been completed."
                )

            if not self.match.player1 or not self.match.player2:
                raise PermissionDenied(
                    "Both players must be assigned before submitting the result."
                )

            round_number = self.match.round_number
            tournament = self.match.tournament

            # CORRECTION: Save the result inside the transaction.
            form.save_result(self.match)

            # Advance the bracket after saving the result.
            advance_tournament(tournament, round_number)

            # CORRECTION: Check whether every tournament match is completed.
            unfinished_matches = Match.objects.filter(
                tournament=tournament
            ).exclude(
                status=Match.Status.COMPLETED
            ).exists()

            final_round = Match.objects.filter(
                tournament=tournament
            ).order_by(
                "-round_number"
            ).values_list(
                "round_number",
                flat=True
            ).first()

            if not unfinished_matches and final_round is not None:
                final_matches = Match.objects.filter(
                    tournament=tournament,
                    round_number=final_round
                )

                # CORRECTION: Award points only when the last round
                # contains exactly one completed final match.
                if final_matches.count() == 1:
                    tournament.status = Tournament.Status.COMPLETED
                    tournament.save(update_fields=["status"])

                    award_tournament_points(tournament)

        if tournament.status == Tournament.Status.COMPLETED:
            return redirect('tournament-awards', tournament_pk=tournament.pk)

        return redirect(
            "tournament-matches",
            pk=tournament.pk
        )




class MatchUpdateView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    UpdateView
):
    model = Match
    form_class = MatchUpdateForm
    template_name = "matches/match_update_form.html"
    pk_url_kwarg = "match_pk"

    def get_queryset(self):
        return Match.objects.select_related(
            "tournament",
            "tournament__organizer",
        )

    def test_func(self):
        match = self.get_object()
        return match.tournament.organizer == self.request.user

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["tournament"] = self.object.tournament
        return kwargs

    def get_form(self, form_class=None):
        form = super().get_form(form_class)

        if self.object.status == Match.Status.COMPLETED:
            form.fields["player1"].disabled = True
            form.fields["player2"].disabled = True

        return form

    def get_initial(self):
        initial = super().get_initial()

        if self.object.status == Match.Status.COMPLETED:
            sets = MatchSet.objects.filter(
                match=self.object
            ).order_by("set_number")

            for match_set in sets:
                number = match_set.set_number

                initial[f"set{number}_player1"] = (
                    match_set.player1_games
                )
                initial[f"set{number}_player2"] = (
                    match_set.player2_games
                )

        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["match"] = self.object

        if "result_form" not in context:
            context["result_form"] = MatchResultForm(
                initial=self.get_initial(), match=self.object
            )

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        match_form = self.get_form()
        result_form = MatchResultForm(request.POST, match=self.object)

        match_valid = match_form.is_valid()

        result_valid = True

        if self.object.status == Match.Status.COMPLETED:
            result_valid = result_form.is_valid()

        if match_valid and result_valid:
            return self.forms_valid(match_form, result_form)

        return self.forms_invalid(match_form, result_form)

    def forms_valid(self, match_form, result_form):
        with transaction.atomic():
            match = Match.objects.select_for_update().get(
                pk=self.object.pk
            )

            match_form.instance = match
            self.object = match_form.save()

            if match.status == Match.Status.COMPLETED:
                result_form.save_result(match)

        return redirect(
            "tournament-matches",
            pk=self.object.tournament.pk,
        )

    def forms_invalid(self, match_form, result_form):
        return self.render_to_response(
            self.get_context_data(
                form=match_form,
                result_form=result_form,
            )
        )
