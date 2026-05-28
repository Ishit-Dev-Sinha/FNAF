import cv2
import mediapipe as mp
import pygame as pg
import math

class HandGestureController:
    def __init__(self, screen_width, screen_height):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils

        # Camera setup
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        # Screen dimensions
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Gesture state
        self.virtual_mouse_pos = [screen_width // 2, screen_height // 2]
        self.is_clicking = False
        self.click_cooldown = 0
        self.gesture_enabled = True

    def get_distance(self, point1, point2):
        return math.sqrt((point1.x - point2.x)**2 + (point1.y - point2.y)**2)

    def update(self):
        if not self.gesture_enabled:
            return None, False

        ret, frame = self.cap.read()
        if not ret:
            return None, False

        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = self.hands.process(rgb_frame)

        click_detected = False

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Get key landmarks
                thumb_tip = hand_landmarks.landmark[4]
                index_tip = hand_landmarks.landmark[8]
                middle_tip = hand_landmarks.landmark[12]

                # Convert hand position to screen coordinates
                # Use index finger tip for cursor position
                x = int(index_tip.x * self.screen_width)
                y = int(index_tip.y * self.screen_height)

                # Smooth cursor movement
                self.virtual_mouse_pos[0] = int(0.8 * self.virtual_mouse_pos[0] + 0.2 * x)
                self.virtual_mouse_pos[1] = int(0.8 * self.virtual_mouse_pos[1] + 0.2 * y)

                # Click detection: thumb and index finger close together
                distance = self.get_distance(thumb_tip, index_tip)

                if distance < 0.05 and self.click_cooldown <= 0:
                    click_detected = True
                    self.is_clicking = True
                    self.click_cooldown = 30  # Prevent multiple clicks
                else:
                    self.is_clicking = False

                # Draw landmarks on frame
                self.mp_drawing.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)

        # Update cooldown
        if self.click_cooldown > 0:
            self.click_cooldown -= 1

        # Show camera feed (optional - you can remove this if you don't want the camera window)
        cv2.imshow('Hand Gesture Control', frame)
        cv2.waitKey(1)

        return tuple(self.virtual_mouse_pos), click_detected

    def toggle_gesture_control(self):
        self.gesture_enabled = not self.gesture_enabled

    def is_enabled(self):
        """Check if gesture control is enabled"""
        return self.gesture_enabled

    def get_cursor_position(self):
        """Get current cursor position"""
        return tuple(self.virtual_mouse_pos)

    def stop(self):
        """Stop the gesture controller"""
        if hasattr(self, 'cap') and self.cap is not None:
            self.cap.release()
        cv2.destroyAllWindows()

    def cleanup(self):
        """Cleanup method for backward compatibility"""
        self.stop()