from django import forms

from .models import Comment

class CommentForm(forms.ModelForm):

    class Meta:

        model = Comment
        fields = ['content']

        labels = {'content': 'Your content'}

        widgets ={
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Write your comment', 'maxlength': 500})
        }

        help_texts = {'content': 'Maximum 500 characters!'}