import cv2
from ultralytics import YOLO

model = YOLO("yolo26n.pt")

cap = cv2.VideoCapture("C:/Users/Surap/Downloads/13450758_1080_1920_30fps.mp4")


sep_id = set()
frame_count = 0

while True:
    ok, frame = cap.read()
    if not ok:
        break
    results = model.track(frame, persist=True, verbose=False, classes=[2, 3, 5, 7], tracker="bytetrack.yaml")
    frame_count += 1

    r = results[0]
    if r.boxes.id is not None:
        for i in r.boxes.id.int().tolist():
            sep_id.add(i)
    
    img = r.plot()                                      
    small = cv2.resize(img, None, fx=0.5, fy=0.5)    
    cv2.imshow("CCTS", small)                       
    if cv2.waitKey(1) == ord("q"):                   
        break

cap.release()
cv2.destroyAllWindows()
print(f"Successfully run total {frame_count} frame")
print(f"Total {len(sep_id)} unique IDs")
