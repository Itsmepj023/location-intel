from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import F
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.sessions.models import Session
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from core.models import City, Area
import json


class HeatmapDataView(APIView):
    def get(self, request):
        city_name = request.query_params.get('city', 'Pune')
        try:
            city = City.objects.get(name=city_name)
            areas_qs = Area.objects.filter(city=city).values(
                'name', 'latitude', 'longitude', 
                'foot_traffic', 'population_density',
                'daily_orders', 'existing_stores'
            )
            
            areas_list = list(areas_qs)
            
            stats = {
                'total_areas': len(areas_list),
                'avg_foot_traffic': 0,
                'total_orders': 0,
                'top_area': '',
            }
            
            if areas_list:
                stats['total_areas'] = len(areas_list)
                stats['avg_foot_traffic'] = sum(a['foot_traffic'] for a in areas_list) // len(areas_list)
                stats['total_orders'] = sum(a['daily_orders'] for a in areas_list)
                stats['top_area'] = max(areas_list, key=lambda x: x['foot_traffic'])['name']
            
            return Response({
                'heatmap_data': areas_list,
                'stats': stats
            })
        except City.DoesNotExist:
            return Response({'error': 'City not found'}, status=status.HTTP_404_NOT_FOUND)

class AreaScoreView(APIView):
    def get(self, request):
        city_name = request.query_params.get('city', 'Pune')
        try:
            city = City.objects.get(name=city_name)
            areas = Area.objects.filter(city=city)
            
            scored_areas = []
            for area in areas:
                demand = (area.foot_traffic * 0.4 + 
                         (area.daily_orders / max(area.population_density, 1)) * 100 * 0.3 +
                         (1 / max(area.existing_stores + 1, 1)) * 100 * 0.3)
                
                competition = area.existing_stores / max(area.population_density, 1) * 10000
                growth = demand * (1 - min(competition, 1))
                
                scored_areas.append({
                    'name': area.name,
                    'demand_score': round(demand, 2),
                    'growth_score': round(growth, 2),
                    'foot_traffic': area.foot_traffic,
                    'daily_orders': area.daily_orders,
                    'existing_stores': area.existing_stores,
                    'competition': round(competition, 2),
                })
            
            scored_areas.sort(key=lambda x: x['demand_score'], reverse=True)
            return Response({'areas': scored_areas})
        except City.DoesNotExist:
            return Response({'error': 'City not found'}, status=status.HTTP_404_NOT_FOUND)

class LocationListView(APIView):
    def get(self, request):
        city_name = request.query_params.get('city', 'Pune')
        try:
            city = City.objects.get(name=city_name)
            locations = Area.objects.filter(city=city).values(
                'name', 'latitude', 'longitude'
            )
            return Response({'locations': list(locations)})
        except City.DoesNotExist:
            return Response({'error': 'City not found'}, status=status.HTTP_404_NOT_FOUND)


@method_decorator(csrf_exempt, name='dispatch')
class AuthView(APIView):
    def post(self, request):
        action = request.data.get('action')
        username = request.data.get('username', '').strip()
        password = request.data.get('password', '')
        
        if not username or not password:
            return Response({'success': False, 'message': 'Username and password required'}, status=status.HTTP_400_BAD_REQUEST)
        
        if action == 'login':
            try:
                user = User.objects.get(username=username)
                if user.check_password(password):
                    login(request, user)
                    return Response({
                        'success': True,
                        'message': f'Welcome, {user.username}!',
                        'user': user.username
                    })
            except User.DoesNotExist as e:
                print(f"Login error: {e}")
            return Response({
                'success': False,
                'message': 'Invalid username or password'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        elif action == 'register':
            if User.objects.filter(username=username).exists():
                return Response({
                    'success': False,
                    'message': 'Username already exists. Try login or different username.'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            if len(password) < 4:
                return Response({
                    'success': False,
                    'message': 'Password must be at least 4 characters'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            user = User.objects.create_user(username=username, password=password)
            login(request, user)
            return Response({
                'success': True,
                'message': 'Account created successfully!',
                'user': user.username
            })
        
        elif action == 'logout':
            if request.user.is_authenticated:
                username = request.user.username
                logout(request)
                return Response({'success': True, 'message': f'Logged out from {username}'})
            return Response({'success': True, 'message': 'Already logged out'})
        
        return Response({'error': 'Invalid action'}, status=status.HTTP_400_BAD_REQUEST)
    
    def get(self, request):
        if request.user.is_authenticated:
            return Response({
                'authenticated': True,
                'user': request.user.username
            })
        return Response({'authenticated': False})

class TestAPIView(APIView):
    def get(self, request):
        return Response({'status': 'ok', 'message': 'API is working'})