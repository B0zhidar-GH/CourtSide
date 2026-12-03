from django.urls import path
from .api_views import TournamentDetailAPIView, TournamentListAPIView
#from .urls import urlpatterns

urlpatterns = [
    path('tournaments/', TournamentListAPIView.as_view(), name='api-tournament-list'),
    path('tournaments/<int:pk>/', TournamentDetailAPIView.as_view(), name='api-tournament-detail'),
]