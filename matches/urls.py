from django.urls import path

from matches.views import MatchCreateView, TournamentMatchesView, MatchResultView, MatchUpdateView

#from tournaments.urls import urlpatterns

urlpatterns = [
    path('tournaments/<int:pk>/matches/create/', MatchCreateView.as_view(), name='match-create'),
    path('tournaments/<int:pk>/matches/', TournamentMatchesView.as_view(), name='tournament-matches'),
    path('matches/<int:match_pk>/result/', MatchResultView.as_view(), name='match-result'),
    path('matches/<int:match_pk>/edit/', MatchUpdateView.as_view(), name='match-edit'),
]