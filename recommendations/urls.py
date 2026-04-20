from django.urls import path
from recommendations.views import TopGrowthView, ProfitabilityView, BusinessStrategyView

urlpatterns = [
    path('growth/', TopGrowthView.as_view(), name='top-growth'),
    path('profitability/', ProfitabilityView.as_view(), name='profitability'),
    path('strategy/', BusinessStrategyView.as_view(), name='business-strategy'),
]