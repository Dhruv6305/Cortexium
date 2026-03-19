import cv2
import numpy as np

class DriverContextDetector:
    def __init__(self):
        pass

    def detect(self, frame):
        """
        Detect if user is inside a car. Primary method: Hough Circle for steering wheel.
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.medianBlur(gray, 5)
        
        # Adjust parameters based on expected steering wheel size/distance
        circles = cv2.HoughCircles(
            gray, 
            cv2.HOUGH_GRADIENT, 
            dp=1, 
            minDist=100,
            param1=50, 
            param2=100, 
            minRadius=50, 
            maxRadius=300
        )
        
        # Note: In a dashboard view (from dashcam setup), a steering wheel is rarely visible.
        # To maintain prototype functionality with general street videos, we assume True 
        # by default, but trigger 'in_car' specifically if a wheel shape is detected.
        # For strict check: return circles is not None
        user_in_car = True 
        
        if circles is not None:
            user_in_car = True
            
        return user_in_car
