from django.contrib import admin
from .models import Conversation, Message, ConversationAnalysis


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'created_at']
    search_fields = ['title']
    list_filter = ['created_at']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'conversation', 'sender', 'order', 'message_preview']
    list_filter = ['sender']
    search_fields = ['message']
    
    def message_preview(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_preview.short_description = 'Message'


@admin.register(ConversationAnalysis)
class ConversationAnalysisAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'conversation', 'overall_score', 'sentiment', 
        'resolution', 'escalation_needed', 'analyzed_at'
    ]
    list_filter = ['sentiment', 'resolution', 'escalation_needed', 'analyzed_at']
    search_fields = ['conversation__title']
    readonly_fields = [
        'conversation', 'clarity_score', 'relevance_score', 'accuracy_score',
        'completeness_score', 'sentiment', 'empathy_score', 
        'avg_response_time_seconds', 'response_time_score', 'resolution',
        'escalation_needed', 'fallback_frequency', 'overall_score', 'analyzed_at'
    ]
