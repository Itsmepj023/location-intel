from django.shortcuts import render
from django.http import JsonResponse
import json
import os
from django.conf import settings

def home(request):
    return render(request, 'base.html')

def health_check(request):
    return JsonResponse({'status': 'ok'})