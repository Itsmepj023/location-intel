import json
import os
from django.core.management.base import BaseCommand
from django.conf import settings
from core.models import City, Area, StoreLocation

class Command(BaseCommand):
    help = 'Load location data from JSON file'
    
    def handle(self, *args, **options):
        data_path = getattr(settings, 'DATA_FILE_PATH', os.path.join(settings.BASE_DIR, 'data.json'))
        
        if not os.path.exists(data_path):
            self.stderr.write(f'Data file not found: {data_path}')
            return
        
        with open(data_path, 'r') as f:
            data = json.load(f)
        
        cities_data = data.get('cities', {})
        
        for city_name, areas in cities_data.items():
            city, created = City.objects.get_or_create(name=city_name)
            if created:
                self.stdout.write(f'Created city: {city_name}')
            
            for area_data in areas:
                area, created = Area.objects.get_or_create(
                    city=city,
                    name=area_data.get('name', ''),
                    defaults={
                        'latitude': area_data.get('lat', 0),
                        'longitude': area_data.get('lng', 0),
                        'foot_traffic': area_data.get('foot_traffic', 0),
                        'population_density': area_data.get('population_density', 0),
                        'daily_orders': area_data.get('daily_orders', 0),
                        'existing_stores': area_data.get('existing_stores', 0),
                    }
                )
                
                if not created:
                    area.foot_traffic = area_data.get('foot_traffic', 0)
                    area.population_density = area_data.get('population_density', 0)
                    area.daily_orders = area_data.get('daily_orders', 0)
                    area.existing_stores = area_data.get('existing_stores', 0)
                    area.save()
                
                store_locations = area_data.get('store_locations', [])
                for loc in store_locations:
                    StoreLocation.objects.get_or_create(
                        area=area,
                        latitude=loc.get('lat'),
                        longitude=loc.get('lng')
                    )
        
        self.stdout.write(self.style.SUCCESS('Data loaded successfully!'))