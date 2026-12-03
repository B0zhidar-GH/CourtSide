from urllib import response

from django.test import TestCase

# Create your tests here.

from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import Tournament


User = get_user_model()


class TournamentAPITests(APITestCase):

    def setUp(self):
        self.organizer = User.objects.create_user(
            username="testorganizer",
            password="testpassword123"
        )

        self.tournament = Tournament.objects.create(
            name="Test Tournament",
            description="A tournament for API testing",
            location="Sofia",
            surface=Tournament.Surface.HARD,
            start_date="2026-12-10",
            end_date="2026-12-12",
            max_players=16,
            organizer=self.organizer,
            status=Tournament.Status.UPCOMING,
            category=Tournament.Category.POINTS_250,
        )

        self.list_url = reverse("api-tournament-list")
        self.detail_url = reverse(
            "api-tournament-detail",
            kwargs={"pk": self.tournament.pk}
        )

    def test_tournament_list_returns_200(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_tournament_list_contains_tournament(self):
        response = self.client.get(self.list_url)

        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Test Tournament")

    def test_tournament_detail_returns_200(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_tournament_detail_contains_correct_data(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.data["name"], "Test Tournament")
        self.assertEqual(response.data["location"], "Sofia")

    def test_nonexistent_tournament_returns_404(self):
        response = self.client.get(
            reverse("api-tournament-detail", kwargs={"pk": 9999})
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_tournament_list_does_not_allow_post(self):

        response = self.client.post(self.list_url, {'name': 'Unauthorized Tournament!'})

    def test_tournament_detail_does_not_allow_delete(self):

        response = self.client.delete(self.detail_url)
        
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

