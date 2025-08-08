from django.contrib import admin
from .models import Profile, Block, Thread, ThreadParticipant, Message, MessageVisibility, MessageReceipt
admin.site.register(Profile); admin.site.register(Block); admin.site.register(Thread); admin.site.register(ThreadParticipant); admin.site.register(Message); admin.site.register(MessageVisibility); admin.site.register(MessageReceipt)
