from django.urls import path
from .views import ConversationCreateView, AnalyzeView, ReportListView

urlpatterns = [
    path('conversations/', ConversationCreateView.as_view(), name='conversation-create'),
    path('analyse/', AnalyzeView.as_view(), name='analyze'),
    path('reports/', ReportListView.as_view(), name='reports'),
]
