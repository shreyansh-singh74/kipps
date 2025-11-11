"""
Management command to analyze unprocessed conversations.
Run as cron job daily at midnight.
"""

from django.core.management.base import BaseCommand
from django.utils import timezone


def run_analysis():
    """
    Function to be called by cron job.
    Import Django models inside to avoid circular imports.
    """
    # Import inside function to avoid circular imports
    from analysis.models import Conversation, ConversationAnalysis
    from analysis.analysis import analyze_conversation
    
    # Find conversations without analysis
    unprocessed = Conversation.objects.filter(analysis__isnull=True)
    
    processed_count = 0
    error_count = 0
    
    for conversation in unprocessed:
        try:
            # Load messages ordered by 'order'
            messages = conversation.messages.all().order_by('order')
            
            if not messages.exists():
                print(f"Skipping conversation {conversation.id}: No messages")
                continue
            
            # Convert to list of dicts
            messages_list = [
                {'sender': m.sender, 'message': m.message}
                for m in messages
            ]
            
            # Run analysis
            analysis_result = analyze_conversation(messages_list)
            
            # Save analysis
            ConversationAnalysis.objects.create(
                conversation=conversation,
                **analysis_result
            )
            
            processed_count += 1
            print(f"Analyzed conversation {conversation.id}")
            
        except Exception as e:
            error_count += 1
            print(f"Error analyzing conversation {conversation.id}: {str(e)}")
    
    print(f"\nAnalysis complete at {timezone.now()}")
    print(f"Processed: {processed_count}")
    print(f"Errors: {error_count}")
    print(f"Total unprocessed found: {len(unprocessed)}")


class Command(BaseCommand):
    """Django management command wrapper."""
    help = 'Analyze all unprocessed conversations'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting analysis of unprocessed conversations...'))
        run_analysis()
        self.stdout.write(self.style.SUCCESS('Done!'))


