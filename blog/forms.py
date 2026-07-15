from django import forms
from .models import Post, Comment, Story

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'slug', 'body', 'image', 'video']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Заголовок поста'}),
            'slug': forms.TextInput(attrs={'placeholder': 'url-slug (например: my-fisrt-post)'}),
            'body': forms.TextInput(attrs={'placeholder': 'Текст поста...', 'rows': 12}),
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['body']
        widgets = {
            'body': forms.Textarea(attrs={'placeholder': 'Написать комментарий...', 'rows': 3}),
        }

class StoryForm(forms.ModelForm):
    class Meta:
        model = Story
        fields = ['image', 'video']

    def clean(self):
        cleaned_data = super().clean()
        image = cleaned_data.get('image')
        video = cleaned_data.get('video')
        if not image and not video:
            raise forms.ValidationError('Загрузи фото или видео для истории.')
        if image and video:
            raise forms.ValidationError('Выбери только один тип файла — фото или видео')
        return cleaned_data