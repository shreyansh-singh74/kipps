from django.db import models


class Conversation(models.Model):
    """Represents a conversation between user and AI."""
    title = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title or f"Conversation {self.id}"


class Message(models.Model):
    """Represents a single message in a conversation."""
    SENDER_CHOICES = [
        ('user', 'User'),
        ('ai', 'AI'),
    ]
    
    conversation = models.ForeignKey(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name='messages'
    )
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    message = models.TextField()
    order = models.IntegerField()

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.sender}: {self.message[:50]}"


class ConversationAnalysis(models.Model):
    """Stores analysis results for a conversation."""
    SENTIMENT_CHOICES = [
        ('positive', 'Positive'),
        ('neutral', 'Neutral'),
        ('negative', 'Negative'),
    ]
    
    conversation = models.OneToOneField(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name='analysis'
    )
    
    # All 12 metric fields
    clarity_score = models.FloatField()
    relevance_score = models.FloatField()
    accuracy_score = models.FloatField()
    completeness_score = models.FloatField()
    sentiment = models.CharField(max_length=10, choices=SENTIMENT_CHOICES)
    empathy_score = models.FloatField()
    avg_response_time_seconds = models.FloatField()
    response_time_score = models.FloatField()
    resolution = models.BooleanField()
    escalation_needed = models.BooleanField()
    fallback_frequency = models.IntegerField()
    overall_score = models.FloatField()
    
    analyzed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-analyzed_at']

    def __str__(self):
        return f"Analysis for {self.conversation}"
