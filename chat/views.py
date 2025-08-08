
import os
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model, login
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .models import Thread, Message, MessageVisibility, Profile, Block, ThreadParticipant
from django.utils import timezone
from django.shortcuts import render, get_object_or_404
from django.utils.timezone import now
from .models import Thread, Message
User = get_user_model()

def landing(request):
    if request.user.is_authenticated:
        return redirect('chat:inbox')
    return render(request, 'chat/landing.html')

@login_required
def inbox(request):
    threads = request.user.threads.all().order_by('-created_at')
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'chat/inbox.html', {'threads':threads, 'users':users})

@login_required
def thread_view(request, thread_id):
    thread = Thread.objects.get(id=thread_id)
    user = request.user
    # Get the other participant (assuming 2 participants per thread)
    other_user = thread.participants.exclude(id=user.id).first()
    messages = thread.messages.order_by('timestamp')
    context = {
        'thread': thread,
        'messages': messages,
        'user': user,
        'other_user': other_user,  # Pass this to the template
    }
    return render(request, 'chat/thread.html', context)
def thread_view(request, thread_id):
    user = request.user
    thread = get_object_or_404(Thread, id=thread_id)

    # Get the other participant (assuming a private chat with 2 participants)
    other_user = thread.participants.exclude(id=user.id).first()

    messages = thread.messages.order_by('timestamp')

    context = {
        'thread': thread,
        'messages': messages,
        'user': user,
        'other_user': other_user,
    }
    return render(request, 'chat/thread.html', context)

@login_required
def create_private(request, other_id):
    other = get_object_or_404(User, id=other_id)
    if Block.objects.filter(blocker=other, blocked=request.user).exists() or Block.objects.filter(blocker=request.user, blocked=other).exists():
        return HttpResponseForbidden('Blocked')
    thread = Thread.get_private_thread(request.user, other)
    return redirect('chat:thread', thread_id=thread.id)

@login_required
def create_group(request):
    if request.method=='POST':
        name = request.POST.get('name','Group')
        ids = request.POST.getlist('participants')
        t = Thread.objects.create(name=name, is_group=True)
        for uid in ids:
            try:
                u = User.objects.get(id=uid); ThreadParticipant.objects.create(thread=t, user=u)
            except: pass
        ThreadParticipant.objects.create(thread=t, user=request.user)
        return redirect('chat:thread', thread_id=t.id)
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'chat/create_group.html', {'users':users})

@login_required
def profile_settings(request):
    p = request.user.profile
    if request.method=='POST':
        p.about = request.POST.get('about','')
        p.allow_others_delete_my_messages = bool(request.POST.get('allow_delete',''))
        avatar = request.FILES.get('avatar')
        if avatar: p.avatar = avatar
        p.save()
        return redirect('chat:profile')
    return render(request,'chat/profile.html', {'profile':p})

@login_required
def block_user(request, user_id):
    other = get_object_or_404(User, id=user_id)
    if request.method=='POST':
        Block.objects.get_or_create(blocker=request.user, blocked=other)
        return redirect('chat:inbox')
    return render(request,'chat/block.html', {'other':other})

@csrf_exempt
@login_required
def upload_media(request):
    f = request.FILES.get('file')
    if not f: return JsonResponse({'error':'no file'}, status=400)
    dest = os.path.join(settings.MEDIA_ROOT, 'uploads')
    os.makedirs(dest, exist_ok=True)
    path = os.path.join(dest, f.name)
    with open(path, 'wb+') as out:
        for chunk in f.chunks(): out.write(chunk)
    return JsonResponse({'url': settings.MEDIA_URL + 'uploads/' + f.name})

from django.contrib.auth.forms import UserCreationForm
def signup(request):
    if request.method=='POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('chat:inbox')
    else:
        form = UserCreationForm()
    return render(request,'chat/signup.html', {'form':form})
