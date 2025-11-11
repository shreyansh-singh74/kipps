from rest_framework import serializers
from .models import Conversation, Message, ConversationAnalysis


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message model with strict validation."""
    
    class Meta:
        model = Message
        fields = ['id', 'sender', 'message', 'order']
        read_only_fields = ['id', 'order']  # order is auto-assigned
    
    def validate_sender(self, value):
        """Ensure sender is exactly 'user' or 'ai'."""
        if value not in ['user', 'ai']:
            raise serializers.ValidationError(
                "Sender must be exactly 'user' or 'ai'"
            )
        return value
    
    def validate_message(self, value):
        """Ensure message is non-empty."""
        if not value or not value.strip():
            raise serializers.ValidationError(
                "Message must be a non-empty string"
            )
        return value


class ConversationSerializer(serializers.ModelSerializer):
    """Serializer for Conversation with nested messages."""
    messages = MessageSerializer(many=True)
    
    class Meta:
        model = Conversation
        fields = ['id', 'title', 'created_at', 'messages']
        read_only_fields = ['id', 'created_at']
    
    def validate_messages(self, value):
        """Ensure at least 1 message."""
        if not value or len(value) < 1:
            raise serializers.ValidationError(
                "List must have at least 1 message"
            )
        return value
    
    def create(self, validated_data):
        """Create conversation with messages."""
        messages_data = validated_data.pop('messages')
        
        # Auto-generate title if not provided
        title = validated_data.get('title', '')
        conversation = Conversation.objects.create(**validated_data)
        
        if not title:
            conversation.title = f"Conversation {conversation.id}"
            conversation.save()
        
        # Create messages with order
        for idx, message_data in enumerate(messages_data):
            Message.objects.create(
                conversation=conversation,
                order=idx,
                **message_data
            )
        
        return conversation


class ConversationAnalysisSerializer(serializers.ModelSerializer):
    """Serializer for ConversationAnalysis with all 12 explicit fields."""
    conversation_id = serializers.IntegerField(source='conversation.id', read_only=True)
    conversation_title = serializers.CharField(source='conversation.title', read_only=True)
    
    class Meta:
        model = ConversationAnalysis
        fields = [
            'id',
            'conversation_id',
            'conversation_title',
            'clarity_score',
            'relevance_score',
            'accuracy_score',
            'completeness_score',
            'sentiment',
            'empathy_score',
            'avg_response_time_seconds',
            'response_time_score',
            'resolution',
            'escalation_needed',
            'fallback_frequency',
            'overall_score',
            'analyzed_at',
        ]
        read_only_fields = ['id', 'analyzed_at']


class ConversationListSerializer(serializers.Serializer):
    """Serializer for accepting raw list of messages."""
    messages = MessageSerializer(many=True)
    title = serializers.CharField(required=False, allow_blank=True)


class AnalyzeRequestSerializer(serializers.Serializer):
    """Serializer for analyze request."""
    conversation_id = serializers.IntegerField()
    
    def validate_conversation_id(self, value):
        """Ensure conversation exists."""
        if not Conversation.objects.filter(id=value).exists():
            raise serializers.ValidationError(
                f"Conversation with id {value} does not exist"
            )
        return value


