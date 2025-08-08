
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
User = get_user_model()

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    about = models.CharField(max_length=255, blank=True)
    allow_others_delete_my_messages = models.BooleanField(default=True)
    def __str__(self):
        return f'Profile({self.user.username})'

class Block(models.Model):
    blocker = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blocks_made')
    blocked = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blocks_received')
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ('blocker','blocked')

class Thread(models.Model):
    name = models.CharField(max_length=255, blank=True, null=True)
    is_group = models.BooleanField(default=False)
    participants = models.ManyToManyField(User, related_name='threads', through='ThreadParticipant')
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.name or f'Thread:{self.id}'
    @staticmethod
    def get_private_thread(user1, user2):
        threads = Thread.objects.filter(is_group=False, participants=user1).filter(participants=user2)
        if threads.exists():
            return threads.first()
        t = Thread.objects.create(is_group=False)
        ThreadParticipant.objects.create(thread=t, user=user1)
        ThreadParticipant.objects.create(thread=t, user=user2)
        return t

class ThreadParticipant(models.Model):
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    allow_others_delete_messages = models.BooleanField(default=True)
    def __str__(self):
        return f'{self.user.username}@{self.thread.id}'

class Message(models.Model):
    MESSAGE_TYPES = (('text','Text'),('image','Image'),('audio','Audio'),('file','File'),('emoji','Emoji'))
    thread = models.ForeignKey(Thread, related_name='messages', on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField(blank=True)
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES, default='text')
    file = models.FileField(upload_to='messages/', blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    edited = models.BooleanField(default=False)
    deleted_for_everyone = models.BooleanField(default=False)
    delete_at = models.DateTimeField(blank=True, null=True)
    delete_my_message_from_others_at = models.DateTimeField(blank=True, null=True)
    def __str__(self):
        return f'{self.user.username}: {self.content[:20]}'

class MessageVisibility(models.Model):
    message = models.ForeignKey(Message, related_name='visibilities', on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    hidden = models.BooleanField(default=False)
    class Meta:
        unique_together = ('message','user')

class MessageReceipt(models.Model):
    message = models.ForeignKey(Message, related_name='receipts', on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    delivered = models.BooleanField(default=False)
    read = models.BooleanField(default=False)
    read_at = models.DateTimeField(blank=True, null=True)
    class Meta:
        unique_together = ('message','user')
