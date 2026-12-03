#from django.db.transaction import commit
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.views.generic import UpdateView, DeleteView
from django.urls import reverse
from .models import Comment

from matches.models import Match
from tournaments.models import Tournament
from .forms import CommentForm
from .models import Comment


# Create your views here.


class CommentCreateView(LoginRequiredMixin, View):

    def post(self, request, *args, **kwargs):

        form = CommentForm(request.POST)

        if form.is_valid():

            comment = form.save(commit=False)
            comment.author = request.user

            if 'tournament_pk' in kwargs:
                comment.tournament = get_object_or_404(Tournament, pk=kwargs['tournament_pk'])

                redirect_url = 'tournament-detail'
                redirect_kwargs = {'pk': comment.tournament.pk}

            else:

                comment.match = get_object_or_404(Match, pk=kwargs['match_pk'])

                redirect_url = 'tournament-matches'
                redirect_kwargs = {'pk': comment.match.tournament.pk}

            comment.save()

            return redirect(redirect_url, **redirect_kwargs)

        if 'tournament_pk' in kwargs:

            return redirect('tournament-detail', pk=kwargs['tournament_pk'])

        match = get_object_or_404(Match, pk=kwargs['match_pk'])

        return redirect('tournament-matches', pk=match.tournament.pk)



class CommentUpdateView(LoginRequiredMixin, UpdateView):

    model = Comment
    form_class = CommentForm
    template_name = 'community/comment_update.html'

    def get_queryset(self):

        return Comment.objects.filter(author=self.request.user)

    def get_success_url(self):

        if self.object.tournament:

            return reverse('tournament-detail', kwargs={'pk': self.object.tournament.pk})

        return reverse('tournament-matches', kwargs={'pk': self.object.match.tournament.pk})


class CommentDeleteView(LoginRequiredMixin, DeleteView):

    model = Comment
    template_name = 'community/comment_confirm.html'

    def get_queryset(self):

        return Comment.objects.filter(author=self.request.user)

    def get_success_url(self):
        if self.object.tournament:
            return reverse('tournament-detail', kwargs={'pk': self.object.tournament.pk})

        return reverse('tournament-matches', kwargs={'pk': self.object.match.tournament.pk})

