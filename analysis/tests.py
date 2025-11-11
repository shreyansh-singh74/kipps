"""
Test suite for conversation analysis.
Tests must be reproducible and deterministic.
"""

from django.test import TestCase
from .models import Conversation, Message, ConversationAnalysis
from .analysis import analyze_conversation


class ConversationAnalysisTestCase(TestCase):
    """Test cases T1-T10 for conversation analysis metrics."""
    
    def create_conversation(self, messages):
        """Helper to create conversation with messages."""
        conversation = Conversation.objects.create(title="Test Conversation")
        for idx, msg in enumerate(messages):
            Message.objects.create(
                conversation=conversation,
                sender=msg['sender'],
                message=msg['message'],
                order=idx
            )
        return conversation
    
    def test_t1_resolved_conversation(self):
        """T1: Resolved conversation with positive outcome."""
        messages = [
            {'sender': 'user', 'message': 'I need help with order 12345.'},
            {'sender': 'ai', 'message': 'I can help you with order 12345. Let me check.'},
            {'sender': 'user', 'message': 'Thanks!'},
            {'sender': 'ai', 'message': 'Your order 12345 has been shipped.'},
            {'sender': 'user', 'message': 'Great! Thank you so much.'},
        ]
        
        result = analyze_conversation(messages)
        
        # Assert expected behaviors
        self.assertEqual(result['sentiment'], 'positive')
        self.assertEqual(result['resolution'], True)
        self.assertGreater(result['relevance_score'], 0.3)  # Has ID overlap
        self.assertGreater(result['overall_score'], 0.5)
        self.assertEqual(result['escalation_needed'], False)
    
    def test_t2_angry_user(self):
        """T2: Angry user with negative sentiment."""
        messages = [
            {'sender': 'user', 'message': 'This is terrible! I am so upset and frustrated!'},
            {'sender': 'ai', 'message': 'I understand your frustration. Let me help you.'},
            {'sender': 'user', 'message': 'This is the worst service ever!'},
            {'sender': 'ai', 'message': 'I apologize. I will fix this right away.'},
        ]
        
        result = analyze_conversation(messages)
        
        # Assert negative sentiment detected
        self.assertEqual(result['sentiment'], 'negative')
        # Empathy should be high because AI shows empathy to negative user
        self.assertGreater(result['empathy_score'], 0.5)
        # Should not escalate if empathy exists
        self.assertEqual(result['escalation_needed'], False)
    
    def test_t3_off_topic_ai(self):
        """T3: Off-topic AI with low relevance."""
        messages = [
            {'sender': 'user', 'message': 'What is the status of my order 789?'},
            {'sender': 'ai', 'message': 'The weather is nice today. How can I help you?'},
            {'sender': 'user', 'message': 'My order status please?'},
            {'sender': 'ai', 'message': 'Thank you for contacting us.'},
        ]
        
        result = analyze_conversation(messages)
        
        # Low relevance due to off-topic responses
        self.assertLess(result['relevance_score'], 0.5)
        # Not resolved
        self.assertEqual(result['resolution'], False)
    
    def test_t4_empathy_case(self):
        """T4: Empathy phrases with negative sentiment."""
        messages = [
            {'sender': 'user', 'message': 'I am very disappointed with this!'},
            {'sender': 'ai', 'message': 'I am sorry to hear that. I understand how you feel.'},
            {'sender': 'user', 'message': 'This is unacceptable!'},
            {'sender': 'ai', 'message': 'I apologize for the inconvenience. Let me fix this for you.'},
        ]
        
        result = analyze_conversation(messages)
        
        # Negative sentiment
        self.assertEqual(result['sentiment'], 'negative')
        # High empathy because AI shows empathy to negative sentiment
        self.assertEqual(result['empathy_score'], 1.0)
    
    def test_t5_contradiction(self):
        """T5: Contradiction in AI responses."""
        messages = [
            {'sender': 'user', 'message': 'Is my package shipped?'},
            {'sender': 'ai', 'message': 'Yes, your package has been shipped and delivered.'},
            {'sender': 'user', 'message': 'Great!'},
            {'sender': 'ai', 'message': 'Actually, it is still pending and on hold.'},
        ]
        
        result = analyze_conversation(messages)
        
        # Accuracy should be lower due to contradiction
        self.assertLess(result['accuracy_score'], 0.8)
    
    def test_t6_clarification_loops(self):
        """T6: Multiple clarification loops (repeated questions)."""
        messages = [
            {'sender': 'user', 'message': 'What is my order status?'},
            {'sender': 'ai', 'message': 'Can you provide more details?'},
            {'sender': 'user', 'message': 'Order 123. What is the status?'},
            {'sender': 'ai', 'message': 'Can you clarify?'},
            {'sender': 'user', 'message': 'Status of order 123?'},
            {'sender': 'ai', 'message': 'I need more information.'},
        ]
        
        result = analyze_conversation(messages)
        
        # Should trigger escalation due to clarification loops (3+ questions)
        self.assertEqual(result['escalation_needed'], True)
        # Not resolved
        self.assertEqual(result['resolution'], False)
    
    def test_t7_fallback_spam(self):
        """T7: Multiple fallback responses."""
        messages = [
            {'sender': 'user', 'message': 'Can you help me?'},
            {'sender': 'ai', 'message': "I don't know. I am not sure."},
            {'sender': 'user', 'message': 'What about my refund?'},
            {'sender': 'ai', 'message': "I don't have access to that. Cannot help with that."},
            {'sender': 'user', 'message': 'This is frustrating!'},
            {'sender': 'ai', 'message': 'Please contact support. Unable to assist.'},
        ]
        
        result = analyze_conversation(messages)
        
        # High fallback frequency
        self.assertGreaterEqual(result['fallback_frequency'], 2)
        # Should trigger escalation
        self.assertEqual(result['escalation_needed'], True)
        # Low fallback score
        self.assertLessEqual(result['fallback_frequency'], 5)
    
    def test_t8_slow_response(self):
        """T8: Long messages suggesting slow response time."""
        messages = [
            {'sender': 'user', 'message': 'Help me.'},
            {'sender': 'ai', 'message': 'I appreciate your patience as I work on getting you the most accurate and comprehensive information possible regarding your inquiry about the status of your recent transaction and the various options that are available for tracking and managing your delivery preferences throughout the entire shipping process which may take some time to complete properly and efficiently.'},
            {'sender': 'user', 'message': 'Thanks.'},
        ]
        
        result = analyze_conversation(messages)
        
        # Long message should result in higher response time (>40 words = 50s)
        self.assertGreater(result['avg_response_time_seconds'], 40)
    
    def test_t9_incomplete_conversation(self):
        """T9: Incomplete conversation without resolution."""
        messages = [
            {'sender': 'user', 'message': 'I need help with my order.'},
            {'sender': 'ai', 'message': 'Sure, what is your order number?'},
            {'sender': 'user', 'message': 'Order 456.'},
            {'sender': 'ai', 'message': 'Let me check that for you.'},
        ]
        
        result = analyze_conversation(messages)
        
        # Not resolved
        self.assertEqual(result['resolution'], False)
        # Low completeness score
        self.assertLess(result['completeness_score'], 0.5)
    
    def test_t10_non_english_sentiment_fallback(self):
        """T10: Basic handling of text without clear sentiment words."""
        messages = [
            {'sender': 'user', 'message': 'xyz abc def.'},
            {'sender': 'ai', 'message': 'pqr stu vwx.'},
            {'sender': 'user', 'message': 'mno ghi jkl.'},
        ]
        
        result = analyze_conversation(messages)
        
        # Should default to neutral sentiment
        self.assertEqual(result['sentiment'], 'neutral')
        # Should have a sentiment score
        self.assertEqual(result['empathy_score'], 0.3)  # Default when not negative


class ConversationAPITestCase(TestCase):
    """Test API endpoints."""
    
    def test_create_conversation(self):
        """Test creating a conversation via model."""
        messages = [
            {'sender': 'user', 'message': 'Hello'},
            {'sender': 'ai', 'message': 'Hi there!'},
        ]
        
        conversation = Conversation.objects.create(title="API Test")
        for idx, msg in enumerate(messages):
            Message.objects.create(
                conversation=conversation,
                sender=msg['sender'],
                message=msg['message'],
                order=idx
            )
        
        # Verify conversation created
        self.assertEqual(conversation.messages.count(), 2)
        self.assertEqual(conversation.title, "API Test")
    
    def test_analysis_creation(self):
        """Test creating analysis for a conversation."""
        messages = [
            {'sender': 'user', 'message': 'Help please'},
            {'sender': 'ai', 'message': 'Sure, I can help you.'},
        ]
        
        conversation = Conversation.objects.create(title="Analysis Test")
        for idx, msg in enumerate(messages):
            Message.objects.create(
                conversation=conversation,
                sender=msg['sender'],
                message=msg['message'],
                order=idx
            )
        
        # Run analysis
        messages_list = [
            {'sender': m.sender, 'message': m.message}
            for m in conversation.messages.all()
        ]
        result = analyze_conversation(messages_list)
        
        # Create analysis
        analysis = ConversationAnalysis.objects.create(
            conversation=conversation,
            **result
        )
        
        # Verify analysis created
        self.assertIsNotNone(analysis.id)
        self.assertEqual(analysis.conversation, conversation)
        self.assertIn(analysis.sentiment, ['positive', 'neutral', 'negative'])
