import cv2
import numpy as np

class BlinkDetector:
    def __init__(self):
        self.EYE_AR_THRESH = 0.3  # Eye aspect ratio threshold
        self.EYE_AR_CONSEC_FRAMES = 3  # Number of consecutive frames for blink
        self.counter = 0
        self.total = 0

    def eye_aspect_ratio(self, eye):
        # Compute euclidean distances between the two sets of vertical eye landmarks
        A = np.linalg.norm(eye[1] - eye[5])
        B = np.linalg.norm(eye[2] - eye[4])

        # Compute euclidean distance between horizontal eye landmarks
        C = np.linalg.norm(eye[0] - eye[3])

        # Compute eye aspect ratio
        ear = (A + B) / (2.0 * C)
        return ear

    def detect_blink(self, face_landmarks):
        if not face_landmarks or 'left_eye' not in face_landmarks or 'right_eye' not in face_landmarks:
            return False

        # Get coordinates for both eyes
        left_eye = np.array(face_landmarks['left_eye'])
        right_eye = np.array(face_landmarks['right_eye'])

        # Calculate eye aspect ratios
        left_ear = self.eye_aspect_ratio(left_eye)
        right_ear = self.eye_aspect_ratio(right_eye)

        # Average eye aspect ratio
        ear = (left_ear + right_ear) / 2.0

        # Check if eye aspect ratio is below threshold
        if ear < self.EYE_AR_THRESH:
            self.counter += 1
        else:
            if self.counter >= self.EYE_AR_CONSEC_FRAMES:
                self.total += 1
                return True
            self.counter = 0

        return False