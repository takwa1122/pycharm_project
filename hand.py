import cv2
import mediapipe as mp
import serial
import time

# ==========================
# 🔧 CONFIGURATION
# ==========================
# Initialize serial connection to ESP32
esp32 = serial.Serial('COM3', 115200, timeout=1)
time.sleep(2)  # Wait for ESP32 to reset

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1,
                       min_detection_confidence=0.9, min_tracking_confidence=0.9)

def detect_fingers(hand_landmarks):
    tips = [4, 8, 12, 16, 20]
    pips = [2, 6, 10, 14, 18]
    finger_names = ["Thumb", "Index", "Middle", "Ring", "Pinky"]
    raised = []

    index_tip = hand_landmarks.landmark[tips[1]].x
    pinky_tip = hand_landmarks.landmark[tips[4]].x
    hand_type = "Right" if index_tip < pinky_tip else "Left"

    # Thumb detection
    thumb_tip = tips[0]
    thumb_mcp = pips[0]
    if (hand_type == "Right" and hand_landmarks.landmark[thumb_tip].x > hand_landmarks.landmark[thumb_mcp].x) or \
       (hand_type == "Left" and hand_landmarks.landmark[thumb_tip].x < hand_landmarks.landmark[thumb_mcp].x):
        raised.append("Thumb")

    # Other fingers
    for i in range(1, 5):
        if hand_landmarks.landmark[tips[i]].y < hand_landmarks.landmark[pips[i]].y:
            raised.append(finger_names[i])

    return raised, len(raised)

# ==========================
# 📷 Start Camera
# ==========================
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise IOError("Cannot open webcam")

print("🎥 Camera started. Press 'q' to quit.")

last_sent = ""

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            raised, count = detect_fingers(hand_landmarks)
            text = f"Fingers: {count} ({', '.join(raised)})" if raised else "Closed Hand"
            cv2.putText(frame, text, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

            # ✅ Send to ESP32 via Serial
            message = ",".join(raised)
            if message != last_sent:  # Avoid redundant messages
                esp32.write((message + "\n").encode())
                last_sent = message
    else:
        # Hand not detected → turn all LEDs off
        esp32.write(b"\n")
        last_sent = ""

    cv2.imshow("🖐️ Finger Detection", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
esp32.close()
