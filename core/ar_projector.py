import cv2
import numpy as np
import time

class ARProjector:
    def __init__(self):
        self.start_time = time.time()
        # Modern Automotive Palette (BGR)
        self.cyan_glow = (255, 235, 0)
        self.emerald = (110, 235, 70)
        self.neon_amber = (0, 165, 255)
        self.crimson = (45, 45, 255)
        self.electric_blue = (255, 175, 40)
        self.text_white = (245, 245, 245)
        self.text_dim = (160, 160, 160)
        self.glass_bg = (18, 18, 22)

    def _draw_rounded_rect(self, img, pt1, pt2, color, radius=12, thickness=-1):
        x1, y1 = int(pt1[0]), int(pt1[1])
        x2, y2 = int(pt2[0]), int(pt2[1])
        r = min(radius, abs(x2 - x1) // 2, abs(y2 - y1) // 2)
        
        if thickness < 0:
            cv2.rectangle(img, (x1 + r, y1), (x2 - r, y2), color, -1)
            cv2.rectangle(img, (x1, y1 + r), (x2, y2 - r), color, -1)
            cv2.circle(img, (x1 + r, y1 + r), r, color, -1)
            cv2.circle(img, (x2 - r, y1 + r), r, color, -1)
            cv2.circle(img, (x1 + r, y2 - r), r, color, -1)
            cv2.circle(img, (x2 - r, y2 - r), r, color, -1)
        else:
            cv2.line(img, (x1 + r, y1), (x2 - r, y1), color, thickness, cv2.LINE_AA)
            cv2.line(img, (x1 + r, y2), (x2 - r, y2), color, thickness, cv2.LINE_AA)
            cv2.line(img, (x1, y1 + r), (x1, y2 - r), color, thickness, cv2.LINE_AA)
            cv2.line(img, (x2, y1 + r), (x2, y2 - r), color, thickness, cv2.LINE_AA)
            cv2.ellipse(img, (x1 + r, y1 + r), (r, r), 180, 0, 90, color, thickness, cv2.LINE_AA)
            cv2.ellipse(img, (x2 - r, y1 + r), (r, r), 270, 0, 90, color, thickness, cv2.LINE_AA)
            cv2.ellipse(img, (x2 - r, y2 - r), (r, r), 0, 0, 90, color, thickness, cv2.LINE_AA)
            cv2.ellipse(img, (x1 + r, y2 - r), (r, r), 90, 0, 90, color, thickness, cv2.LINE_AA)

    def _draw_ground_turn_arrow(self, frame, maneuver, dist_m, scale, w, h):
        """
        Renders a ground-projected 3D turn corridor with a wide, distinct,
        unmistakable arrowhead pointing into the destination lane.
        """
        is_left = "left" in maneuver.lower()
        curve_dir = -1.0 if is_left else 1.0
        is_portrait = h > w

        # -------------------------------------------------------------
        # 1. Distance Dynamics (Progression 0.0 at 100m -> 1.0 at 0m)
        # -------------------------------------------------------------
        prog = float(np.clip((100.0 - dist_m) / 100.0, 0.0, 1.0))

        # Dynamic depth span along ground plane Z
        z_start = (1.0 - prog) * 22.0 + prog * 4.0
        z_end = (1.0 - prog) * 30.0 + prog * 18.0

        num_pts = 20
        z_vals = np.linspace(z_start, z_end, num_pts)

        # -------------------------------------------------------------
        # 2. Metric Ribbon Shaft (Biased to Target Lane)
        # -------------------------------------------------------------
        ribbon_3d_left = []
        ribbon_3d_right = []

        base_half_w = 0.35 + 0.35 * prog
        lane_origin_bias = curve_dir * (0.85 + 0.50 * prog)

        for z in z_vals:
            t = (z - z_start) / max(0.01, (z_end - z_start))
            # Smooth quadratic trajectory into turn pocket
            lateral_sweep = lane_origin_bias + curve_dir * (3.2 * (t ** 1.8))
            
            # Shaft narrows slightly toward the head
            w_metric = base_half_w * (1.0 - 0.20 * t)
            y_ground = 1.25  # Camera height above asphalt

            ribbon_3d_left.append([lateral_sweep - w_metric, y_ground, z])
            ribbon_3d_right.append([lateral_sweep + w_metric, y_ground, z])

        # -------------------------------------------------------------
        # 3. High-Definition Expanded Arrowhead (Distinct Triangle Cap)
        # -------------------------------------------------------------
        # Tangent vector of the turn end
        last_left = ribbon_3d_left[-1]
        last_right = ribbon_3d_right[-1]
        shaft_end_center = [
            (last_left[0] + last_right[0]) / 2.0,
            1.25,
            (last_left[2] + last_right[2]) / 2.0
        ]

        # Arrowhead sizing in metric world space
        # Wings must be significantly wider than the shaft to survive projection
        head_length = 2.4 + 1.2 * prog
        wing_span = 1.8 + 0.8 * prog
        
        # Tip extends forward and sharply in the direction of the turn
        tip_x = shaft_end_center[0] + curve_dir * (head_length * 0.9)
        tip_z = shaft_end_center[2] + (head_length * 0.4)
        arrow_tip = [tip_x, 1.25, tip_z]

        # Wing base positions with inward notch barb
        # Left Wing
        wing_l_x = shaft_end_center[0] + (curve_dir * 0.2) - wing_span
        wing_l_z = shaft_end_center[2] - 0.5
        arrow_wing_l = [wing_l_x, 1.25, wing_l_z]

        # Right Wing
        wing_r_x = shaft_end_center[0] + (curve_dir * 0.2) + wing_span
        wing_r_z = shaft_end_center[2] - 0.5
        arrow_wing_r = [wing_r_x, 1.25, wing_r_z]

        # Assemble closed 3D polygon
        contour_3d = (
            ribbon_3d_left +
            [arrow_wing_l, arrow_tip, arrow_wing_r] +
            ribbon_3d_right[::-1]
        )
        obj_pts = np.array(contour_3d, dtype=np.float32)

        # -------------------------------------------------------------
        # 4. Camera Intrinsics & Ground Projection
        # -------------------------------------------------------------
        focal_length = w * 1.05 if is_portrait else w * 0.95
        cx = w / 2.0
        cy = h * 0.52 if is_portrait else h * 0.56

        camera_matrix = np.array([
            [focal_length, 0, cx],
            [0, focal_length, cy],
            [0, 0, 1]
        ], dtype=np.float32)

        dist_coeffs = np.zeros((4, 1), dtype=np.float32)

        pitch_angle = np.radians(7.0 if is_portrait else 6.0)
        rvec = np.array([pitch_angle, 0.0, 0.0], dtype=np.float32)
        tvec = np.array([0.0, 0.0, 0.0], dtype=np.float32)

        img_pts, _ = cv2.projectPoints(obj_pts, rvec, tvec, camera_matrix, dist_coeffs)
        poly_2d = img_pts.reshape(-1, 2).astype(np.int32)

        # -------------------------------------------------------------
        # 5. Volumetric Render with Accentuated Head Border
        # -------------------------------------------------------------
        overlay = frame.copy()
        mint_fill = (120, 240, 110)
        neon_rim = (220, 255, 210)

        # Fill total ribbon + head shape
        cv2.fillPoly(overlay, [poly_2d], mint_fill)
        cv2.addWeighted(overlay, 0.72, frame, 0.28, 0, frame)

        # Outer sharp rim
        cv2.polylines(frame, [poly_2d], isClosed=True, color=neon_rim,
                      thickness=max(1, int(2.5 * scale)), lineType=cv2.LINE_AA)

        # Draw an inner notch contour line across the head base to separate shaft from tip
        head_indices = np.array([poly_2d[len(ribbon_3d_left)], 
                                 poly_2d[len(ribbon_3d_left) + 1], 
                                 poly_2d[len(ribbon_3d_left) + 2]], np.int32)
        cv2.polylines(frame, [head_indices], isClosed=False, color=(255, 255, 255),
                      thickness=max(2, int(3 * scale)), lineType=cv2.LINE_AA)

    def render_ui(self, frame, telemetry):
        h, w = frame.shape[:2]
        is_portrait = h > w
        scale = w / 1280.0 if not is_portrait else w / 720.0
        font = cv2.FONT_HERSHEY_DUPLEX

        # -------------------------------------------------------------
        # 1. TOP GLASSMORPHIC STATUS CAPSULE
        # -------------------------------------------------------------
        bar_w = int(w * 0.92) if is_portrait else int(w * 0.52)
        bar_h = int(58 * scale)
        bar_x = int(w * 0.04) if is_portrait else (w - bar_w) // 2
        bar_y = int(h * 0.04)

        overlay = frame.copy()
        # Frosted glass core
        self._draw_rounded_rect(overlay, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), self.glass_bg, radius=int(14 * scale), thickness=-1)
        cv2.addWeighted(overlay, 0.82, frame, 0.18, 0, frame)
        # Subtle glowing neon border
        self._draw_rounded_rect(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (75, 75, 85), radius=int(14 * scale), thickness=1)

        # Content Division
        f_scale = 0.48 * scale
        text_y = bar_y + int(bar_h * 0.64)

        # Dynamic Traffic Indicator
        t_val = telemetry.get('traffic', 'Normal')
        t_col = self.crimson if telemetry.get('traffic_status') == "red" else (self.neon_amber if telemetry.get('traffic_status') == "yellow" else self.emerald)
        cv2.circle(frame, (bar_x + int(24 * scale), text_y - int(6 * scale)), int(4 * scale), t_col, -1, cv2.LINE_AA)
        cv2.putText(frame, "TRAFFIC", (bar_x + int(36 * scale), text_y - int(8 * scale)), cv2.FONT_HERSHEY_SIMPLEX, 0.32 * scale, self.text_dim, 1, cv2.LINE_AA)
        cv2.putText(frame, t_val.upper(), (bar_x + int(36 * scale), text_y + int(8 * scale)), font, f_scale * 0.95, self.text_white, 1, cv2.LINE_AA)

        # Center Speed Limit Badge (Subtle metallic ring)
        circle_x = bar_x + int(bar_w * 0.50)
        circle_y = bar_y + int(bar_h * 0.50)
        c_rad = int(20 * scale)
        limit_val = str(telemetry.get('speed_limit', 40))
        cv2.circle(frame, (circle_x, circle_y), c_rad, self.crimson, max(2, int(2.5 * scale)), cv2.LINE_AA)
        cv2.circle(frame, (circle_x, circle_y), c_rad - 2, (245, 245, 245), -1, cv2.LINE_AA)
        offset_x = int(10 * scale) if len(limit_val) == 2 else int(15 * scale)
        cv2.putText(frame, limit_val, (circle_x - offset_x, circle_y + int(7 * scale)), cv2.FONT_HERSHEY_DUPLEX, 0.55 * scale, (20, 20, 20), 1, cv2.LINE_AA)

        # Dynamic Safety Rating
        s_val = telemetry.get('safety', 'Low Risk')
        s_col = self.crimson if "Critical" in s_val else (self.neon_amber if "Moderate" in s_val else self.emerald)
        cv2.circle(frame, (bar_x + int(bar_w * 0.68), text_y - int(6 * scale)), int(4 * scale), s_col, -1, cv2.LINE_AA)
        cv2.putText(frame, "SAFETY", (bar_x + int(bar_w * 0.68) + int(12 * scale), text_y - int(8 * scale)), cv2.FONT_HERSHEY_SIMPLEX, 0.32 * scale, self.text_dim, 1, cv2.LINE_AA)
        cv2.putText(frame, s_val.upper(), (bar_x + int(bar_w * 0.68) + int(12 * scale), text_y + int(8 * scale)), font, f_scale * 0.95, self.text_white, 1, cv2.LINE_AA)

        # -------------------------------------------------------------
        # 2. GROUND-PROJECTED 3D CURVED TURN ARROW
        # -------------------------------------------------------------
        maneuver = telemetry.get('maneuver', '')
        dist = telemetry.get('distance', 999)
        maneuver_lower = maneuver.lower()
        if ("turn" in maneuver_lower or "ramp" in maneuver_lower or "exit" in maneuver_lower) and dist <= 100:
            self._draw_ground_turn_arrow(frame, maneuver_lower, dist, scale, w, h)

        # -------------------------------------------------------------
        # 3. COMPACT FLOATING MANEUVER DISTANCE PILL
        # -------------------------------------------------------------
        if maneuver and dist < 500:
            dist_txt = f"{int(dist)}m"
            inst_txt = maneuver.upper()
            d_w = int(220 * scale)
            d_h = int(36 * scale)
            d_x = (w - d_w) // 2
            d_y = bar_y + bar_h + int(14 * scale)

            pill_overlay = frame.copy()
            self._draw_rounded_rect(pill_overlay, (d_x, d_y), (d_x + d_w, d_y + d_h), (25, 26, 32), radius=int(8 * scale), thickness=-1)
            cv2.addWeighted(pill_overlay, 0.85, frame, 0.15, 0, frame)
            self._draw_rounded_rect(frame, (d_x, d_y), (d_x + d_w, d_y + d_h), (70, 75, 85), radius=int(8 * scale), thickness=1)

            cv2.putText(frame, dist_txt, (d_x + int(14 * scale), d_y + int(d_h * 0.68)), font, 0.48 * scale, self.emerald, 1, cv2.LINE_AA)
            cv2.putText(frame, inst_txt[:16], (d_x + int(70 * scale), d_y + int(d_h * 0.68)), cv2.FONT_HERSHEY_SIMPLEX, 0.40 * scale, self.text_white, 1, cv2.LINE_AA)

        # -------------------------------------------------------------
        # 4. DIGITAL COCKPIT SPEEDOMETER (Bottom-Left)
        # -------------------------------------------------------------
        speed_val = str(telemetry.get('speed', 0))
        sp_x = int(w * 0.05)
        sp_y = int(h * 0.90) if not is_portrait else int(h * 0.87)

        # Double-layer soft glow
        cv2.putText(frame, speed_val, (sp_x, sp_y), font, 1.8 * scale, (20, 20, 20), int(6 * scale), cv2.LINE_AA)
        cv2.putText(frame, speed_val, (sp_x, sp_y), font, 1.8 * scale, self.text_white, max(2, int(2.5 * scale)), cv2.LINE_AA)
        
        # Micro unit label
        cv2.putText(frame, "KM/H", (sp_x + int(len(speed_val) * 36 * scale) + int(8 * scale), sp_y - int(8 * scale)),
                    cv2.FONT_HERSHEY_DUPLEX, 0.55 * scale, self.emerald, 1, cv2.LINE_AA)

        return frame