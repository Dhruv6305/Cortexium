import argparse
import cv2
import time
import os

from core.video_input import VideoInput
from core.driver_context import DriverContextDetector
from core.vehicle_detector import VehicleDetector
from core.lane_detector import LaneDetector
from core.distance_estimator import DistanceEstimator
from core.behavior_analyzer import BehaviorAnalyzer
from core.rule_engine import RuleEngine
from core.feedback_display import FeedbackDisplay
from core.session_summary import SessionSummary
from utils.smoothing import Smoother

def main():
    parser = argparse.ArgumentParser(description="CORTEXIUM - Context-Aware AI Driving Assistant")
    parser.add_argument("--source", type=str, default="0", help="Video source (webcam index or file path)")
    parser.add_argument("--ar_mode", type=lambda x: (str(x).lower() == 'true'), default=True, help="Enable AR display mode")
    args = parser.parse_args()

    print("🧠 Initializing Cortexium System...")
    
    # Init modules
    video_in = VideoInput(args.source)
    context_detector = DriverContextDetector()
    vehicle_detector = VehicleDetector()
    lane_detector = LaneDetector()
    dist_estimator = DistanceEstimator()
    behavior_analyzer = BehaviorAnalyzer()
    rule_engine = RuleEngine()
    feedback_display = FeedbackDisplay()
    session_summary = SessionSummary()
    
    # Smoothers
    score_smoother = Smoother(alpha=0.8)
    
    prev_time = time.time()
    
    print("🚀 Pipeline active. Press 'q' to exit.")
    
    while True:
        ret, frame = video_in.get_frame()
        if not ret:
            print("End of video stream or error.")
            break
            
        # FPS calc
        current_time = time.time()
        fps = 1 / (current_time - prev_time) if (current_time - prev_time) > 0 else 0
        prev_time = current_time

        # 1. Driver Context
        in_car = context_detector.detect(frame)
        
        if not in_car:
            cv2.putText(frame, "System Idle - Driver Not Detected", (50, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            cv2.imshow("CORTEXIUM OS", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            continue

        # 2. Vehicle Detection
        detections = vehicle_detector.detect(frame)
        
        # 3. Lane Detection
        lane_lines, lane_center, lane_offset = lane_detector.detect(frame)
        
        # 4. Distance Estimation
        min_dist, distances, collision_risk = dist_estimator.estimate(detections)
        
        # 5. Behavior Analysis
        metrics = behavior_analyzer.analyze(lane_offset, min_dist)
        
        # 6. Rule Engine
        score, suggestions = rule_engine.evaluate(metrics, collision_risk)
        
        # Smooth score to avoid jittering
        smoothed_score = int(score_smoother.smooth(score))
        
        # Update Session Summary
        session_summary.update(smoothed_score, suggestions)
        
        # 7. AR Feedback Display
        if args.ar_mode:
            display_frame = feedback_display.display(
                frame, detections, distances, collision_risk,
                lane_lines, lane_center, smoothed_score, suggestions
            )
            
            # Draw FPS
            cv2.putText(display_frame, f"FPS: {int(fps)}", (20, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 2)
                        
            cv2.imshow("CORTEXIUM OS", display_frame)
        else:
            cv2.imshow("CORTEXIUM OS", frame)
            
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    video_in.release()
    cv2.destroyAllWindows()
    
    session_summary.print_summary()

if __name__ == "__main__":
    main()
