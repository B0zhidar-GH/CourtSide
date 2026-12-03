from rest_framework import generics
from rest_framework.permissions import AllowAny

from .models import Tournament
from .serializers import TournamentSerializer

class TournamentListAPIView(generics.ListAPIView):

    queryset = Tournament.objects.all().order_by('-created_at')
    serializer_class = TournamentSerializer
    permission_classes = [AllowAny]

class TournamentDetailAPIView(generics.RetrieveAPIView):

    queryset = Tournament.objects.all()
    serializer_class = TournamentSerializer
    permission_classes = [AllowAny]