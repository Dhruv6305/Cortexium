import cv2
import numpy as np

class FeedbackDisplay:
    def __init__(self):
        self.font = cv2.FONT_HERSHEY_SIMPLEX
        
        # Sleeker AR UI configuration (Vision Pro inspired Glassmorphism)
        self.ui_colors = {
            'safe': (200, 255, 200),        # Soft Green
            'warning': (50, 200, 255),      # Soft Amber/Yellow
            'danger': (50, 50, 255),        # Soft Red
            'bg_glass': (30, 30, 30),       # Translucent Dark
            'text_light': (240, 240, 240),  # Off-White
        }
        
    def _draw_glass_panel(self, img, x1, y1, x2, y2, alpha=0.4):
        # Creates a smooth "frosted glass" style background
        overlay = img.copy()
        cv2.rectangle(overlay, (x1, y1), (x2, y2), self.ui_colors['bg_glass'], -1)
        cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0, img)
        # Subtle border
        cv2.rectangle(img, (x1, y1), (x2, y2), (100, 100, 100), 1)

    def _draw_ar_brackets(self, img, x1, y1, x2, y2, color, thickness=2, length=15):
        # Draw Vision-Pro style corner brackets instead of full bounding box
        cv2.line(img, (x1, y1), (x1 + length, y1), color, thickness)
        cv2.line(img, (x1, y1), (x1, y1 + length), color, thickness)
        
        cv2.line(img, (x2, y1), (x2 - length, y1), color, thickness)
        cv2.line(img, (x2, y1), (x2, y1 + length), color, thickness)
        
        cv2.line(img, (x1, y2), (x1 + length, y2), color, thickness)
        cv2.line(img, (x1, y2), (x1, y2 - length), color, thickness)
        
        cv2.line(img, (x2, y2), (x2 - length, y2), color, thickness)
        cv2.line(img, (x2, y2), (x2, y2 - length), color, thickness)

    def display(self, frame, detections, distances, collision_risk, lane_lines, lane_center, score, suggestions):
        h, w = frame.shape[:2]
        
        # A. Vehicle Overlays (Sleeker AR Style)
        for det, dist in zip(detections, distances):
            # To reduce visual clutter, ignore vehicles farther than 35 meters
            if dist > 35:
                continue
                
            x1, y1, x2, y2, cls_id, conf = det
            
            box_color = self.ui_colors['danger'] if dist < 10 else self.ui_colors['warning'] if dist < 20 else self.ui_colors['safe']
            
            # Draw sleek AR brackets rather than a full distracting box
            self._draw_ar_brackets(frame, x1, y1, x2, y2, box_color, 2, 15)
            
            class_name = "Vehicle"
            if cls_id == 2: class_name = "Car"
            elif cls_id == 3: class_name = "Bike"
            elif cls_id == 5: class_name = "Bus"
            elif cls_id == 7: class_name = "Truck"
            
            label = f"{class_name} {dist:.1f}m"
            (tw, th), _ = cv2.getTextSize(label, self.font, 0.4, 1)
            
            # Floating label pin
            cx = x1 + (x2 - x1) // 2
            cy = y1
            
            # Line mapping object to the floating label
            cv2.line(frame, (cx, cy), (cx, cy - 15), box_color, 1)
            cv2.circle(frame, (cx, cy), 3, box_color, -1)
            
            # AR background label
            lbl_x1 = cx - (tw // 2) - 10
            lbl_y1 = cy - 15 - th - 10
            lbl_x2 = cx + (tw // 2) + 10
            lbl_y2 = cy - 15
            
            self._draw_glass_panel(frame, lbl_x1, lbl_y1, lbl_x2, lbl_y2, 0.6)
            cv2.putText(frame, label, (lbl_x1 + 10, lbl_y2 - 6), self.font, 0.4, self.ui_colors['text_light'], 1)
            
            # Subtle danger indicator
            if dist < 10:
                cv2.line(frame, (x1, y2 + 5), (x2, y2 + 5), self.ui_colors['danger'], 3)

        # C. Lane Visualization (Thinner, floating lines)
        for line in lane_lines:
            x1, y1, x2, y2 = line
            # Mask out lines that draw over the vehicle dashboard
            y_max_draw = int(h * 0.85)
            if y1 > y_max_draw and y2 > y_max_draw:
                continue
                
            # Subtle glowing line effect
            overlay = frame.copy()
            cv2.line(overlay, (x1, y1), (x2, y2), (255, 255, 255), 3)
            cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
            cv2.line(frame, (x1, y1), (x2, y2), (240, 240, 240), 1)
            
        # Center guide - futuristic dash dot pattern
        offset_color = self.ui_colors['danger'] if abs(w//2 - lane_center) > 40 else self.ui_colors['safe']
        for y_dot in range(int(h*0.65), int(h*0.85), 20):
            cv2.circle(frame, (lane_center, y_dot), 2, offset_color, -1)
        
        # D. Floating Alerts - Minimal Approach
        y_offset = int(h * 0.15)
        for sugg in suggestions:
            sugg_fmt = sugg.upper()
            
            is_critical = "WARNING" in sugg_fmt or "COLLISION" in sugg_fmt
            if is_critical:
                (sw, sh), _ = cv2.getTextSize(sugg_fmt, self.font, 0.7, 2)
                
                # Draw minimal Warning Triangle (Yellow filled, Black border, like the uploaded sign)
                cx = w // 2
                tri_h = 36
                tri_half_w = 22
                
                tri_top = (cx, y_offset - tri_h//2 - 5)
                tri_bl = (cx - tri_half_w, y_offset + tri_h//2)
                tri_br = (cx + tri_half_w, y_offset + tri_h//2)
                triangle_cnt = np.array([tri_top, tri_bl, tri_br], dtype=np.int32)
                
                # Yellow fill
                cv2.drawContours(frame, [triangle_cnt], 0, (0, 215, 255), -1) 
                # Dark thick border
                cv2.drawContours(frame, [triangle_cnt], 0, (30, 30, 30), 3)
                
                # Black exclamation mark
                cv2.putText(frame, "!", (cx - 6, y_offset + tri_h//2 - 4), self.font, 0.9, (0, 0, 0), 3)
                
                # Print suggestion minimally below triangle
                alert_x = cx - (sw // 2)
                cv2.putText(frame, sugg_fmt, (alert_x, y_offset + tri_h//2 + 25), self.font, 0.7, (0, 215, 255), 2)
                y_offset += 75
            else:
                (sw, sh), _ = cv2.getTextSize(sugg_fmt, self.font, 0.5, 1)
                alert_x = (w // 2) - (sw // 2)
                
                cv2.putText(frame, sugg_fmt, (alert_x, y_offset), self.font, 0.5, self.ui_colors['warning'], 1)
                y_offset += 30

        # E. Minimal HUD
        hud_w = 220
        hud_h = 70
        hud_x = w // 2 - hud_w // 2
        hud_y = h - hud_h - 20 # Bottom center HUD
        
        self._draw_glass_panel(frame, hud_x, hud_y, hud_x + hud_w, hud_y + hud_h, 0.7)
        
        status_color = self.ui_colors['safe'] if score > 80 else self.ui_colors['warning'] if score > 50 else self.ui_colors['danger']
        
        # Score circle indicator
        cv2.circle(frame, (hud_x + 35, hud_y + 35), 22, status_color, 2)
        
        score_str = str(score)
        (sc_w, sc_h), _ = cv2.getTextSize(score_str, self.font, 0.6, 1)
        cv2.putText(frame, score_str, (hud_x + 35 - sc_w//2, hud_y + 35 + sc_h//2), self.font, 0.6, self.ui_colors['text_light'], 1)
        
        cv2.putText(frame, "CORTEXIUM AI", (hud_x + 75, hud_y + 30), self.font, 0.4, (180, 180, 180), 1)
        status_text = "SYSTEM ACTIVE" if score > 50 else "CAUTION ADVISED"
        cv2.putText(frame, status_text, (hud_x + 75, hud_y + 55), self.font, 0.4, status_color, 1)
        
        return frame
