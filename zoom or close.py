import cv2
import mediapipe as mp
import math
import subprocess
import os

# MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mp_draw = mp.solutions.drawing_utils

# Open Camera
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera open nahi ho saka!")
    exit()

box_size = 100
chrome_open = False

while True:

    success, frame = cap.read()

    if not success:
        print("Frame receive nahi hui.")
        break

    # Mirror image
    frame = cv2.flip(frame, 1)

    # Convert to RGB
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Hand Detection
    results = hands.process(rgb)

    if results.multi_hand_landmarks:

        for hand in results.multi_hand_landmarks:

            h, w, c = frame.shape

            # Thumb Tip & Index Tip
            thumb = hand.landmark[4]
            index = hand.landmark[8]

            x1 = int(thumb.x * w)
            y1 = int(thumb.y * h)

            x2 = int(index.x * w)
            y2 = int(index.y * h)

            # Draw points
            cv2.circle(frame, (x1, y1), 10, (0, 255, 0), -1)
            cv2.circle(frame, (x2, y2), 10, (0, 255, 0), -1)

            # Draw line
            cv2.line(frame, (x1, y1), (x2, y2), (255, 0, 0), 3)

            # Distance
            distance = math.hypot(x2 - x1, y2 - y1)

            # Box Size
            box_size = int(distance * 2)
            box_size = max(60, min(box_size, 350))

            start_x = max(0, min(x2 - box_size // 2, w - box_size))
            start_y = max(0, min(y2 - box_size // 2, h - box_size))

            # Draw Rectangle
            cv2.rectangle(
                frame,
                (start_x, start_y),
                (start_x + box_size, start_y + box_size),
                (0, 255, 255),
                -1
            )

            # Open Chrome
            if distance > 180 and not chrome_open:
                try:
                    subprocess.Popen(["open", "-a", "Google Chrome"])   # macOS
                    chrome_open = True
                except:
                    print("Chrome open nahi hua.")

            # Close Chrome
            if distance < 50 and chrome_open:
                try:
                    os.system("pkill 'Google Chrome'")   # macOS
                    chrome_open = False
                except:
                    print("Chrome close nahi hua.")

            # Draw Hand Landmarks
            mp_draw.draw_landmarks(
                frame,
                hand,
                mp_hands.HAND_CONNECTIONS
            )

    # Display Box Size
    cv2.putText(
        frame,
        f"Box Size : {box_size}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255, 255, 255),
        2
    )

    # Show Window
    cv2.imshow("Hand Tracking", frame)

    # Quit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

#Release Camera
cap.release()
cv2.destroyAllWindows()
cv2.destroyAllWindows()