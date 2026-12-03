from django.urls import path

from .views import CommentCreateView, CommentUpdateView, CommentDeleteView

urlpatterns = [
    path('tournament/<int:tournament_pk>/comment/', CommentCreateView.as_view(), name='tournament_comment'),
    path('match/<int:match_pk>/comment/', CommentCreateView.as_view(), name='match_comment'),
    path('comment/<int:pk>/edit/', CommentUpdateView.as_view(), name='comment-edit'),
    path('comment/<int:pk>/delete/', CommentDeleteView.as_view(), name='comment-delete')

]