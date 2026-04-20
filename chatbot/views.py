from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from core.models import City, Area

class ChatbotView(APIView):
    def post(self, request):
        user_message = request.data.get('message', '').lower()
        
        response = self._generate_response(user_message)
        
        return Response({
            'response': response['text'],
            'type': response.get('type', 'text'),
            'data': response.get('data')
        })
    
    def _generate_response(self, message):
        if any(word in message for word in ['best', 'top', 'where', 'which area', 'recommend', 'open']):
            return self._handle_location_query(message)
        
        elif any(word in message for word in ['why', 'reason', 'explain', 'analysis']):
            return self._handle_analysis_query(message)
        
        elif any(word in message for word in ['profit', 'earn', 'money', 'returns', 'investment']):
            return self._handle_profit_query(message)
        
        elif any(word in message for word in ['growth', 'growing', 'fastest', 'emerging', 'trending']):
            return self._handle_growth_query(message)
        
        elif any(word in message for word in ['cafe', 'coffee', 'restaurant', 'gym', 'bakery', 'pharmacy', 'store']):
            return self._handle_store_type_query(message)
        
        elif any(word in message for word in ['help', 'what', 'how', '?']):
            return self._handle_help()
        
        else:
            return {
                'text': "I'm your Location Intelligence Assistant. Ask me about:\n• Best areas to open a business\n• Why an area is recommended\n• Expected profits\n• Growth opportunities\n• Specific business types\n\nTry: 'Where should I open a café in Pune?'"
            }
    
    def _handle_location_query(self, message):
        try:
            city = City.objects.first() or City.objects.get(name='Pune')
            areas = Area.objects.filter(city=city).order_by('-foot_traffic')[:3]
            
            if 'cafe' in message or 'coffee' in message:
                filtered = [a for a in areas if a.foot_traffic > 50]
                area = filtered[0] if filtered else areas[0]
                return {
                    'text': f"Best area for a café: {area.name}\n\nReasons:\n• High foot traffic: {area.foot_traffic}/100\n• Daily orders: {area.daily_orders}\n• Existing stores: {area.existing_stores}\n\nThis area has excellent potential due to the high customer flow.",
                    'data': {'area': area.name, 'type': 'Café'}
                }
            
            return {
                'text': f"Top 3 recommended areas:\n\n" + "\n".join([
                    f"{i+1}. {a.name} - Score: {a.foot_traffic + a.daily_orders//10}"
                    for i, a in enumerate(areas)
                ]),
                'data': {'areas': [a.name for a in areas]}
            }
        except:
            return {'text': 'Please load data first using the load_data command.'}
    
    def _handle_analysis_query(self, message):
        area_name = self._extract_area_name(message)
        if area_name:
            try:
                area = Area.objects.get(name__icontains=area_name)
                demand = area.foot_traffic * 0.4 + (area.daily_orders / max(area.population_density, 1)) * 30
                competition = area.existing_stores / max(area.population_density, 1) * 10000
                
                return {
                    'text': f"Analysis for {area.name}:\n\n"
                           f"📊 Demand Score: {round(demand, 1)}/100\n"
                           f"🏢 Competition: {round(competition, 2)}/100\n"
                           f"🚶 Foot Traffic: {area.foot_traffic}/100\n"
                           f"👥 Population: {area.population_density:,}\n\n"
                           f"{'✅ Recommended' if demand > 40 else '⚠️ Moderate' if demand > 25 else '❌ Not recommended'} for new business"
                }
            except Area.DoesNotExist:
                return {'text': f'Area "{area_name}" not found. Try: Baner, Pimpri, Wakad, Hinjewadi'}
        
        return {'text': 'Which area would you like analyzed? Try: "Why is Baner recommended?"'}
    
    def _handle_profit_query(self, message):
        area_name = self._extract_area_name(message)
        if area_name:
            try:
                area = Area.objects.get(name__icontains=area_name)
                base_profit = area.daily_orders * 30 * 0.15 * (1 - area.existing_stores * 0.1)
                
                return {
                    'text': f"Profit estimate for {area.name}:\n\n"
                           f"💰 Expected monthly profit: ₹{int(base_profit):,}\n"
                           f"📈 Initial investment needed: ₹{int(base_profit * 6):,}\n"
                           f"⏰ Break-even: ~6 months\n"
                           f"⚠️ Risk level: {'Low' if area.existing_stores < 2 else 'Medium'}"
                }
            except:
                return {'text': f'Area "{area_name}" not found.'}
        
        return {'text': 'Which area interests you? Try: "What profit in Baner?"'}
    
    def _handle_growth_query(self, message):
        try:
            city = City.objects.first()
            areas = Area.objects.filter(city=city)
            
            growth_data = []
            for area in areas:
                demand = area.foot_traffic * 0.4 + (area.daily_orders / max(area.population_density, 1)) * 30
                competition = area.existing_stores / max(area.population_density, 1) * 10000
                growth = demand * (1 - min(competition, 1))
                growth_data.append((area, growth))
            
            growth_data.sort(key=lambda x: x[1], reverse=True)
            top_3 = growth_data[:3]
            
            return {
                'text': "🔥 Top 3 Emerging Business Opportunities:\n\n" + "\n".join([
                    f"{i+1}. {a[0].name} - Growth Score: {round(a[1], 1)}/100\n"
                    f"   📍 {a[0].foot_traffic}% foot traffic, {a[0].existing_stores} competitors"
                    for i, a in enumerate(top_3)
                ]),
                'data': {'opportunities': [{'area': a[0].name, 'score': round(a[1], 1)} for a in top_3]}
            }
        except:
            return {'text': 'Please load data first.'}
    
    def _handle_store_type_query(self, message):
        store_types = {
            'cafe': ('Café', 'High foot traffic areas'),
            'coffee': ('Café', 'High foot traffic areas'),
            'restaurant': ('Restaurant', 'High daily orders'),
            'gym': ('Gym', 'Dense population'),
            'bakery': ('Bakery', 'Residential areas'),
            'pharmacy': ('Pharmacy', 'Low competition'),
        }
        
        for key, (store_type, reason) in store_types.items():
            if key in message:
                try:
                    areas = Area.objects.filter(city=City.objects.first())[:3]
                    return {
                        'text': f"Best areas for {store_type}:\n\n" + "\n".join([
                            f"• {a.name} - {reason}" for a in areas
                        ]),
                        'data': {'type': store_type}
                    }
                except:
                    pass
        
        return {'text': 'I can help with: Café, Restaurant, Gym, Bakery, Pharmacy. What type interests you?'}
    
    def _handle_help(self):
        return {
            'text': "🤖 Location Intelligence Assistant\n\n"
                   "I can answer:\n\n"
                   "📍 Location queries:\n"
                   "'Where to open a café in Pune?'\n\n"
                   "📊 Analysis:\n"
                   "'Why is Baner recommended?'\n\n"
                   "💰 Profits:\n"
                   "'What profit in Wakad?'\n\n"
                   "🔥 Growth:\n"
                   "'Show fastest growing areas'\n\n"
                   "🏪 Business types:\n"
                   "'Best areas for gym'\n\n"
                   "Try one of these questions!"
        }
    
    def _extract_area_name(self, message):
        areas = ['baner', 'pimpri', 'wakad', 'hinjewadi', 'lohegaon', 'khadki', 'viman nagar']
        for area in areas:
            if area in message:
                return area.capitalize()
        return None