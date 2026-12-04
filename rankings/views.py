from lib2to3.fixes.fix_input import context

from django.db.models import Model
from django.views.generic import ListView, DetailView

from accounts.models import Account
from tournaments.models import Tournament
from .models import RankingEntry, RankingSeason, TournamentAward
from django.contrib.auth import get_user_model

Account = get_user_model()

# Create your views here.


class RankingListView(ListView):
    model = RankingEntry
    template_name = "rankings/ranking_list.html"
    context_object_name = "entries"

    def get_queryset(self):
        seasons = RankingSeason.objects.order_by("-start_date")
        self.selected_season = None

        season_id = self.request.GET.get("season")

        if season_id:
            self.selected_season = seasons.filter(pk=season_id).first()

        if self.selected_season is None:
            self.selected_season = seasons.first()

        if self.selected_season is None:
            return RankingEntry.objects.none()

        return (
            RankingEntry.objects
            .filter(season=self.selected_season)
            .select_related("player")
            .order_by("-points", "-wins", "player__username")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["seasons"] = RankingSeason.objects.order_by("-start_date")
        context["selected_season"] = self.selected_season
        return context



class PlayerRankingView(DetailView):

    model = Account
    template_name = 'rankings/player-detail.html'
    context_object_name = 'player'
    pk_url_kwarg = 'player_pk'

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        context['ranking_entries'] = (RankingEntry.objects.filter(player=self.object)
                                      .select_related('season').order_by('-season__start_date'))

        context['tournament_awards'] = (self.object.tournament_awards.select_related(
            'tournament', 'season').order_by('-season__start_date'))

        return context

class TournamentAwardsView(DetailView):

    model = Tournament
    template_name = 'rankings/tournament-awards.html'
    context_object_name = 'tournament'
    pk_url_kwarg = 'tournament_pk'

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        context['awards'] = (TournamentAward.objects.filter(tournament=self.object).
                             select_related('player', 'season').order_by('position', 'player__username'))

        return context