import cv2

def capture_live_photo(output_path='live_photo.jpg'):
    cap = None
    for i in range(3):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            break
        cap.release()
    
    if cap is None or not cap.isOpened():
        return None
    
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    print("Camera opened! Press SPACE when face detected (green box), ESC to cancel")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100))
        
        h, w = frame.shape[:2]
        cv2.circle(frame, (w//2, h//2), 150, (255, 255, 255), 2)
        
        if len(faces) > 0:
            for (x, y, fw, fh) in faces:
                cv2.rectangle(frame, (x, y), (x+fw, y+fh), (0, 255, 0), 3)
            cv2.putText(frame, "FACE DETECTED - Press SPACE", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        else:
            cv2.putText(frame, "Position face in center circle", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        cv2.imshow('Live Camera - Face Capture', frame)
        
        key = cv2.waitKey(1)
        if key == 32 and len(faces) > 0:
            cv2.imwrite(output_path, frame)
            break
        elif key == 27:
            output_path = None
            break
    
    cap.release()
    cv2.destroyAllWindows()
    return output_path
