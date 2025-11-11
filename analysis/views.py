from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.generics import ListAPIView
from django.shortcuts import get_object_or_404

from .models import Conversation, Message, ConversationAnalysis
from .serializers import (
    ConversationSerializer,
    ConversationAnalysisSerializer,
    AnalyzeRequestSerializer,
)
from .analysis import analyze_conversation


class ConversationCreateView(APIView):
    """
    POST /api/conversations/
    Accept: {title?: str, messages: [{sender, message}]} OR raw list
    """
    
    def post(self, request):
        # Handle both formats: dict with title or raw list
        data = request.data
        
        # If data is a list, wrap it
        if isinstance(data, list):
            data = {'messages': data}
        
        serializer = ConversationSerializer(data=data)
        
        if serializer.is_valid():
            conversation = serializer.save()
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class AnalyzeView(APIView):
    """
    POST /api/analyse/
    Input: {conversation_id: int}
    """
    
    def post(self, request):
        serializer = AnalyzeRequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        conversation_id = serializer.validated_data['conversation_id']
        conversation = get_object_or_404(Conversation, id=conversation_id)
        
        # Check if already analyzed
        if hasattr(conversation, 'analysis'):
            return Response(
                {'error': 'Conversation already analyzed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Load messages ordered by 'order'
        messages = conversation.messages.all().order_by('order')
        
        if not messages.exists():
            return Response(
                {'error': 'No messages found in conversation'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Convert to list of dicts
        messages_list = [
            {'sender': m.sender, 'message': m.message}
            for m in messages
        ]
        
        # Run analysis
        analysis_result = analyze_conversation(messages_list)
        
        # Save analysis
        analysis = ConversationAnalysis.objects.create(
            conversation=conversation,
            **analysis_result
        )
        
        # Return analysis
        response_serializer = ConversationAnalysisSerializer(analysis)
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )


class ReportListView(ListAPIView):
    """
    GET /api/reports/
    List all ConversationAnalysis, ordered by analyzed_at DESC
    Optional filters: conversation_id, sentiment
    """
    serializer_class = ConversationAnalysisSerializer
    
    def get_queryset(self):
        queryset = ConversationAnalysis.objects.all().order_by('-analyzed_at')
        
        # Optional filters
        conversation_id = self.request.query_params.get('conversation_id', None)
        if conversation_id:
            queryset = queryset.filter(conversation_id=conversation_id)
        
        sentiment = self.request.query_params.get('sentiment', None)
        if sentiment:
            queryset = queryset.filter(sentiment=sentiment)
        
        return queryset
