from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from core.models import City, Area

class TopGrowthView(APIView):
    def get(self, request):
        city_name = request.query_params.get('city', 'Pune')
        try:
            city = City.objects.get(name=city_name)
            areas = Area.objects.filter(city=city)
            
            growth_list = []
            for area in areas:
                demand_score = (area.foot_traffic * 0.4 + 
                              (area.daily_orders / max(area.population_density, 1)) * 100 * 0.3 +
                              (1 / max(area.existing_stores + 1, 1)) * 100 * 0.3)
                
                competition = area.existing_stores / max(area.population_density, 1) * 10000
                growth_score = demand_score * (1 - min(competition, 1))
                
                opportunities = self._get_opportunities(area, demand_score)
                
                growth_list.append({
                    'area': area.name,
                    'growth_score': round(growth_score, 2),
                    'demand_score': round(demand_score, 2),
                    'competition_level': 'Low' if competition < 0.3 else 'Medium' if competition < 0.6 else 'High',
                    'foot_traffic': area.foot_traffic,
                    'population_density': area.population_density,
                    'existing_stores': area.existing_stores,
                    'recommended_businesses': opportunities,
                    'lat': area.latitude,
                    'lng': area.longitude,
                })
            
            growth_list.sort(key=lambda x: x['growth_score'], reverse=True)
            top_3 = growth_list[:3]
            
            return Response({
                'top_growth_areas': top_3,
                'all_areas': growth_list
            })
        except City.DoesNotExist:
            return Response({'error': 'City not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def _get_opportunities(self, area, demand_score):
        opportunities = []
        
        if area.foot_traffic > 60 and area.existing_stores < 3:
            opportunities.append({
                'type': 'Café/Coffee Shop',
                'reason': 'High foot traffic with low competition',
                'potential': 'High' if demand_score > 50 else 'Medium'
            })
        
        if area.population_density > 15000 and area.existing_stores < 2:
            opportunities.append({
                'type': 'Gym/Fitness Center',
                'reason': 'Dense population, growing health awareness',
                'potential': 'High'
            })
        
        if area.daily_orders > 500 and area.existing_stores < 3:
            opportunities.append({
                'type': 'Cloud Kitchen',
                'reason': 'High order volume, low store density',
                'potential': 'High'
            })
        
        if area.existing_stores < 2:
            opportunities.append({
                'type': 'Pharmacy',
                'reason': 'Essential service with minimal competition',
                'potential': 'Medium'
            })
            opportunities.append({
                'type': 'Bakery',
                'reason': 'Daily necessity, underserved area',
                'potential': 'Medium'
            })
        
        return opportunities[:3]

class ProfitabilityView(APIView):
    def get(self, request):
        area_name = request.query_params.get('area')
        store_type = request.query_params.get('store_type', 'General Store')
        
        try:
            area = Area.objects.get(name=area_name)
            
            base_profit = self._calculate_base_profit(area, store_type)
            risk_level = self._calculate_risk(area)
            customer_segment = self._get_customer_segment(area, store_type)
            pricing = self._get_pricing_strategy(store_type)
            
            return Response({
                'area': area.name,
                'store_type': store_type,
                'expected_monthly_profit': base_profit,
                'risk_level': risk_level,
                'customer_segment': customer_segment,
                'pricing_strategy': pricing,
                'investment_breakdown': {
                    'initial_investment': base_profit * 6,
                    'monthly_operating_cost': base_profit * 0.6,
                    'break_even_months': 6,
                }
            })
        except Area.DoesNotExist:
            return Response({'error': 'Area not found'}, status=status.HTTP_404_NOT_FOUND)
    
    def _calculate_base_profit(self, area, store_type):
        base = area.daily_orders * 30 * 0.15
        
        multipliers = {
            'Café': 1.5,
            'Gym': 2.0,
            'Restaurant': 1.8,
            'Pharmacy': 1.3,
            'Bakery': 1.4,
            'Cloud Kitchen': 1.6,
        }
        
        mult = multipliers.get(store_type, 1.0)
        return round(base * mult * (1 - area.existing_stores * 0.1), 2)
    
    def _calculate_risk(self, area):
        competition = area.existing_stores / max(area.population_density, 1) * 10000
        if competition < 0.3:
            return 'Low'
        elif competition < 0.6:
            return 'Medium'
        return 'High'
    
    def _get_customer_segment(self, area, store_type):
        if area.population_density > 18000:
            return 'Working professionals, Students'
        elif area.foot_traffic > 60:
            return 'Commuters, Shoppers, Families'
        return 'Local residents, Families'
    
    def _get_pricing_strategy(self, store_type):
        strategies = {
            'Café': 'Mid-range (₹150-300 per person)',
            'Gym': 'Premium (₹500-1500 monthly)',
            'Restaurant': 'Mid-range (₹200-500 per person)',
            'Pharmacy': 'Standard (competitive with market)',
            'Bakery': 'Budget-friendly (₹50-200 per item)',
            'Cloud Kitchen': 'Value (₹100-250 per order)',
        }
        return strategies.get(store_type, 'Competitive pricing')

class BusinessStrategyView(APIView):
    def get(self, request):
        area_name = request.query_params.get('area')
        
        try:
            area = Area.objects.get(name=area_name)
            demand_score = (area.foot_traffic * 0.4 + 
                          (area.daily_orders / max(area.population_density, 1)) * 100 * 0.3)
            
            if demand_score > 60:
                tier = 'Premium'
                recommendation = 'High-end café, Boutique, Premium Gym'
            elif demand_score > 40:
                tier = 'Mid-Market'
                recommendation = 'Quick service restaurant, Pharmacy, Bakery'
            else:
                tier = 'Budget'
                recommendation = 'Kirana store, Small pharmacy, Tea stall'
            
            return Response({
                'area': area.name,
                'market_tier': tier,
                'primary_recommendation': recommendation,
                'demand_indicators': {
                    'foot_traffic': area.foot_traffic,
                    'daily_orders': area.daily_orders,
                    'population': area.population_density,
                },
                'strategy': f'Focus on {area.population_density > 15000 and "family-oriented" or "quick-service"} model'
            })
        except Area.DoesNotExist:
            return Response({'error': 'Area not found'}, status=status.HTTP_404_NOT_FOUND)