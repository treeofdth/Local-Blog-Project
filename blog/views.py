from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from .models import Post, Comment, Story
from .forms import PostForm, CommentForm, StoryForm

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('post_list')
    else:
        form = UserCreationForm()
    return render(request, 'blog/register.html', {'form': form})

@require_POST
def like_post(request, id):
    post = get_object_or_404(Post, id=id)
    post.likes += 1
    post.save()
    return JsonResponse({'likes': post.likes})

def post_list(request):
    posts = Post.objects.all()
    
    cutoff = timezone.now() - timedelta(hours=24)
    active_stories = Story.objects.filter(created__gte=cutoff).select_related('author')

    stories_by_author = {}
    for story in active_stories:
        stories_by_author.setdefault(story.author, []).append(story)

    return render(request, 'blog/list.html', {
        'posts': posts,
        'stories_by_author': stories_by_author
    })

def post_detail(request, id):
    post = get_object_or_404(Post, id=id)
    comments = post.comments.all()

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, 'Чтобы оставить комментарий, войди в аккаунт.')
            return redirect('login')
        
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, 'Комментарий добавлен.')
            return redirect('post_detail', id=post.id)
    else:
        comment_form = CommentForm()
    
    return render(request, 'blog/detail.html', {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
    })

@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Пос опубликован.')
            return redirect('post_detail', id=post.id)
    else:
        form = PostForm()
    return render(request, 'blog/post_form.html', {'form': form, 'is_edit': False})

@login_required
def post_edit(request, id):
    post = get_object_or_404(Post, id=id)

    if post.author != request.user:
        messages.error(request, 'Редактировать можно только свои посты.')
        return redirect('post_detail', id=post.id)
    
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Пост обновлён.')
            return redirect('post_detail', id=post.id)
    else:
        form = PostForm(instance=post)
    return render(request, 'blog/post_form.html', {'form': form, 'is_edit': is_edit if False else True})

@login_required
def post_delete(request, id):
    post = get_object_or_404(Post, id=id)

    if post.author != request.user:
        messages.error(request, 'Удалять можно только свои посты.')
        return redirect('post_detail', id=post.id)
    
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Пост удалён.')
        return redirect('post_list')
    
    return render(request, 'blog/post_confirm_delete.html', {'post': post})

@login_required
@require_POST
def comment_delete(request, id):
    comment = get_object_or_404(Comment, id=id)
    post_id = comment.post_id

    if comment.author != request.user:
        messages.error(request, 'Удалять можно только свои комментарии.')
    else:
        comment.delete()
        messages.success(request, 'Комментарий удалён.')

    return redirect('post_detail', id=post_id)

@login_required
def story_create(request):
    if request.method == 'POST':
        form = StoryForm(request.POST, request.FILES)
        if form.is_valid():
            story = form.save(commit=False)
            story.author = request.user
            story.save()
            messages.success(request, 'История опубликована.')
            return redirect('post_list')
    else:
        form = StoryForm()
    return render(request, 'blog/story_form.html', {'form': form})

@login_required
@require_POST
def story_delete(request, id):
    story = get_object_or_404(Story, id=id)
    if story.author != request.user:
        messages.error(request, 'Удалять можно только свои истории.')
    else:
        story.delete()
        messages.success(request, 'История удалена.')
    return redirect('post_list')