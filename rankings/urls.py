from django.urls import path

from .views import RankingListView, PlayerRankingView, TournamentAwardsView

urlpatterns = [
    path('', RankingListView.as_view(), name='ranking-list'),
    path('player/<int:player_pk>/', PlayerRankingView.as_view(), name='player-ranking'),
    path('tournament/<int:tournament_pk>/awards/', TournamentAwardsView.as_view(), name='tournament-awards')
]