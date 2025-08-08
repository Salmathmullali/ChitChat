import json
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from .models import Message
from django.utils import timezone
from datetime import datetime
@csrf_exempt
@login_required
def schedule_delete(request):
    data = json.loads(request.body.decode())
    mid = data.get('id')
    delete_at = data.get('delete_at')
    m = get_object_or_404(Message, id=mid)
    if m.user != request.user:
        return HttpResponseForbidden()
    try:
        dt = datetime.strptime(delete_at, '%Y-%m-%d %H:%M')
        m.delete_at = timezone.make_aware(dt)
        m.save()
        return JsonResponse({'ok':True})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
