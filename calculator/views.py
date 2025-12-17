# calculator/views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

import time
import random
import math
import requests
from concurrent import futures

CALLBACK_URL = "http://localhost:8080/api/calculations/complete/"
AUTH_TOKEN = "8ba1f1945d2a7c6e"

executor = futures.ThreadPoolExecutor(max_workers=1)

def calculate_excavation_volume(calculation_id, data):
    time.sleep(7)
    
    length = data['pit_length']
    width = data['pit_width']
    depth = data['pit_depth']
    angle = data['slope_angle']
    coefficient = data['coefficient']
    
    main_volume = length * width * depth
    
    if angle == 0:
        result = main_volume * coefficient
    else:
        angle_rad = angle * math.pi / 180
        tan = math.tan(angle_rad)
        
        top_length = length + 2 * depth * tan
        top_width = width + 2 * depth * tan
        
        bottom_area = length * width
        top_area = top_length * top_width
        
        pyramid_volume = (depth / 3) * (bottom_area + top_area + math.sqrt(bottom_area * top_area))
        total_volume = pyramid_volume * coefficient
        result = round(total_volume * 100) / 100
    
    if random.random() < 0.1:
        result = -1.0
    
    return {
        "calculation_id": calculation_id,
        "material_id": data['material_id'],
        "volume_result": result,
        "token": AUTH_TOKEN
    }

def callback_function(task):
    try:
        result = task.result()
        print(f"[Django] Calculation completed: {result}")
    except futures._base.CancelledError:
        return
    except Exception as e:
        print(f"[Django] Error in calculation: {e}")
        return
    
    try:
        response = requests.post(CALLBACK_URL, json=result, timeout=3)
        print(f"[Django] Callback sent, status: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"[Django] Failed to send callback: {e}")

@api_view(['POST'])
def calculate_volume(request):
    if not request.data:
        return Response({"error": "No data provided"}, status=status.HTTP_400_BAD_REQUEST)
    
    required_fields = ['calculation_id', 'material_id', 'pit_length', 'pit_width', 'pit_depth', 'slope_angle', 'coefficient']
    
    for field in required_fields:
        if field not in request.data:
            return Response({"error": f"Missing required field: {field}"}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        calculation_id = request.data['calculation_id']
        
        task = executor.submit(calculate_excavation_volume, calculation_id, request.data)
        task.add_done_callback(callback_function)
        
        return Response({
            "status": "calculation_started",
            "calculation_id": calculation_id,
            "message": "Calculation will be processed asynchronously"
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)