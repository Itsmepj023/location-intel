from django.db import models

class City(models.Model):
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

class Area(models.Model):
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='areas')
    name = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    foot_traffic = models.IntegerField(default=0)
    population_density = models.IntegerField(default=0)
    daily_orders = models.IntegerField(default=0)
    existing_stores = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ['city', 'name']
    
    def __str__(self):
        return f"{self.name}, {self.city.name}"
    
    def get_demand_score(self):
        return (self.foot_traffic * 0.4 + 
                (self.daily_orders / max(self.population_density, 1)) * 100 * 0.3 +
                (1 / max(self.existing_stores + 1, 1)) * 100 * 0.3)
    
    def get_growth_score(self):
        demand_score = self.get_demand_score()
        competition_ratio = self.existing_stores / max(self.population_density, 1) * 10000
        return demand_score * (1 - min(competition_ratio, 1))

class StoreLocation(models.Model):
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name='store_locations')
    latitude = models.FloatField()
    longitude = models.FloatField()
    store_type = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Store at {self.area.name}"

class StoreCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    base_score = models.FloatField(default=50.0)
    
    def __str__(self):
        return self.name

class Recommendation(models.Model):
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name='recommendations')
    category = models.ForeignKey(StoreCategory, on_delete=models.CASCADE)
    score = models.FloatField()
    expected_profit = models.FloatField()
    risk_level = models.CharField(max_length=20, choices=[
        ('low', 'Low'), ('medium', 'Medium'), ('high', 'High')
    ])
    customer_segment = models.CharField(max_length=100)
    pricing_strategy = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.category.name} in {self.area.name}"