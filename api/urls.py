from django.urls import path
from api.views import HeatmapDataView, AreaScoreView, LocationListView, AuthView, TestAPIView

urlpatterns = [
    path('heatmap/', HeatmapDataView.as_view(), name='heatmap-data'),
    path('scores/', AreaScoreView.as_view(), name='area-scores'),
    path('locations/', LocationListView.as_view(), name='location-list'),
    path('auth/', AuthView.as_view(), name='auth'),
    path('test/', TestAPIView.as_view(), name='test'),
]