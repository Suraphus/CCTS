import cv2
from ultralytics import YOLO

model = YOLO("yolo26n.pt")

cap = cv2.VideoCapture("C:/Users/Surap/Downloads/13450758_1080_1920_30fps.mp4")

ok, frame = cap.read()
if not ok:
    raise FileNotFoundError("Could not read a frame from the video")

print(frame.shape)


results = model.predict(frame, classes=[2,3,5,7])   
print(type(results), len(results))

r = results[0]

for conf, cls, cord in zip(r.boxes.conf.tolist(), r.boxes.cls.tolist()
                    , r.boxes.xyxy.tolist()):
    print(model.names[int(cls)], round(conf, 2), [int(c) for c in cord ])

print(f"Total vehicles = {len(r.boxes)}")

annotated = r.plot()

if not cv2.imwrite("frame0.jpg", annotated):
    raise SystemExit("Cannot save .jpg")

cv2.imwrite("frame0.jpg", annotated)
