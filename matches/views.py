from multiprocessing import context

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import CreateView, ListView, FormView

from tournaments.models import Tournament
from .forms import MatchForm, MatchResultForm
from .models import Match
from .services import advance_tournament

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

    def form_valid(self, form):

        with transaction.atomic():

            self.match = Match.objects.select_for_update().get(pk=self.match.pk)

            if self.match.status ==Match.Status.COMPLETED:
                raise PermissionDenied('This match has already been completed!')

            if not self.match.player1 or not self.match.player2:
                raise PermissionDenied('Both players must be assigned before submitting the result!')

        round_number = self.match.round_number
        tournament = self.match.tournament

        form.save_result(self.match)

        advance_tournament(tournament=tournament, round_number=round_number)

        return redirect('tournament-matches', pk=tournament.pk)