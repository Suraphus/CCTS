# คู่มือเตรียมความรู้: โปรเจกต์ AI Multi-Camera Tracker (ฉบับ Vite + Vanilla TypeScript)

เอกสารนี้สรุป **สถาปัตยกรรมของระบบ** และเจาะจง **หัวข้อที่คุณต้องไปศึกษาเพิ่มเติม** สำหรับสเปก **Vite + Vanilla TypeScript (ไม่ใช้ UI Framework)** คู่กับ **Python FastAPI + SQLite + Hybrid AI (YOLO + Gemini Vision)** ครับ

---

## 1. ภาพรวมการทำงานของระบบ (System Architecture)

```mermaid
flowchart LR
    subgraph Frontend["Frontend (Vite + Vanilla TypeScript)"]
        Cam["Camera Node (HTML5 Video & Canvas)"]
        Mon["Monitor Dashboard (Typed Leaflet Map & Alerts)"]
    end

    subgraph Backend["Backend (Python FastAPI)"]
        API["REST API (/api/detect)"]
        WS["WebSocket Hub (/ws/monitor)"]
        YOLO["YOLOv8 + ByteTrack (Detect & Track ID)"]
        DB[("SQLite Database (Cameras, Logs, Watchlist)")]
    end

    subgraph CloudAI["Vision AI API"]
        VLM["Gemini Flash Vision (Structured JSON)"]
    end

    Cam -- "1. ส่งเฟรมภาพทุก 1-2 วินาที (Typed fetch)" --> API
    API -- "2. ตรวจจับกรอบรถ/คน" --> YOLO
    YOLO -- "3. ครอปเฉพาะคันใหม่" --> VLM
    VLM -- "4. คืนค่า สี / ประเภท / ทะเบียน" --> API
    API -- "5. บันทึกพิกัด + เวลา" --> DB
    API -- "6. แจ้งเตือนทันทีเมื่อตรงเป้าหมาย" --> WS
    WS -- "7. ส่ง JSON เข้า Interface วาดเส้นทาง" --> Mon
```

---

## 2. แนวทางการเรียน JavaScript ควบคู่ TypeScript แบบไม่หลงทาง

เนื่องจากคุณยังไม่คล่อง JavaScript ข่าวดีคือ **ไม่ต้องไปนั่งเรียน JS แยกรอบหนึ่งแล้วค่อยมาเรียน TS อีกรอบครับ** ให้เรียนรวบยอดบนไฟล์ `.ts` ไปเลย โดยใช้ **กฎ 80/20** คือหยิบเฉพาะฟีเจอร์หลักของ TypeScript ที่ช่วยกันบั๊กได้ดีที่สุดมาใช้ (ข้ามเรื่องขั้นสูงซับซ้อนอย่าง Complex Generics หรือ Decorators ไปก่อนได้เลย)

> [!IMPORTANT]
> **ระวังกับดัก Tutorial Hell:** ไม่ต้องเรียนคอร์ส TypeScript ยาวหลายสิบชั่วโมงจนจบ ให้ศึกษาเฉพาะหัวข้อย่อย (Keywords) ในตารางด้านล่าง ซึ่งครอบคลุมครบทุกส่วนที่ใช้ทำโปรเจกต์นี้แล้วครับ

---

## 3. เจาะลึก 4 หมวดความรู้ที่ต้องศึกษาเพิ่มเติม

### หมวดที่ 1: Frontend ด้วย Vite + Vanilla TypeScript — *จุดโฟกัสหลักของคุณ*

| หัวข้อที่ต้องศึกษา | คำค้นหา (Keywords) สำหรับไปค้นต่อ | เอาไปทำส่วนไหนในโปรเจกต์? |
| :--- | :--- | :--- |
| **1. การขึ้นโปรเจกต์ด้วย Vite & npm** | `npm create vite vanilla-ts`, `ES Modules import export`, `npm install` | สร้างโครงสร้างเว็บที่แปลงโค้ด `.ts` เป็น `.js` ให้อัตโนมัติเวลาแก้โค้ดและกด Save |
| **2. การกำหนดโครงสร้างข้อมูล (Types)** | `TypeScript interface`, `Union Types`, `Optional properties (?)` | กำหนดหน้าตาข้อมูล JSON ของกล้อง รถที่ตรวจเจอ และรายการเฝ้าระวัง ป้องกันการพิมพ์ชื่อฟิลด์ผิด |
| **3. การจัดการหน้าเว็บแบบระบุชนิด (Typed DOM)** | `querySelector<HTMLVideoElement>`, `HTMLInputElement`, `Null check TypeScript`, `addEventListener` | ดึงแท็กจาก HTML มาสั่งงานใน TS อย่างปลอดภัย พร้อมระบบช่วยเดาคำสั่ง (Autocomplete) |
| **4. การส่งข้อมูลแบบไม่ค้างหน้าจอ** | `TypeScript async await`, `fetch API FormData`, `Promise<void>` | ส่งรูปที่แคปจากกล้องไปให้ FastAPI วิเคราะห์และรับผลลัพธ์กลับมาตาม `interface` ที่ตั้งไว้ |
| **5. การดึงภาพจากคลิปและกล้อง** | `HTML5 video`, `navigator.mediaDevices.getUserMedia`, `HTMLCanvasElement`, `CanvasRenderingContext2D`, `canvas.toBlob` | เปิดคลิปจราจรจำลองหลายกล้องหรือเปิด Webcam แล้วตัดภาพทุก 1–2 วินาทีส่งไปตรวจจับ |
| **6. WebSocket และแผนที่ Leaflet ใน TS** | `WebSocket client TypeScript`, `npm i leaflet @types/leaflet`, `L.Map`, `L.Marker`, `L.Polyline`, `L.LatLngExpression` | รับแจ้งเตือน Real-time และสั่งวาดหมุดกล้องพร้อมลากเส้นทางการเคลื่อนที่ของรถบนแผนที่ |

#### ตัวอย่างจุดเชื่อมสำคัญ: การจับคู่ข้อมูลระหว่าง Python กับ TypeScript
เมื่อศึกษาทั้งสองฝั่ง คุณจะเห็นว่าโครงสร้างข้อมูลฝั่งหลังบ้าน (`Pydantic`) กับหน้าบ้าน (`interface`) จะล้อกันเป๊ะแบบนี้ครับ:

```python
# ฝั่งหลังบ้าน Python (FastAPI + Pydantic)
from pydantic import BaseModel

class DetectionAlert(BaseModel):
    camera_id: str
    lat: float
    lng: float
    object_type: str        # "vehicle" หรือ "person"
    color: str
    plate_number: str | None
    timestamp: str
```

```typescript
// ฝั่งหน้าบ้าน TypeScript (ไฟล์ types.ts)
export interface DetectionAlert {
  camera_id: string;
  lat: number;
  lng: number;
  object_type: 'vehicle' | 'person';
  color: string;
  plate_number: string | null;
  timestamp: string;
}
```

---

### หมวดที่ 2: Computer Vision เชิงระบบ (ต่อยอดจาก YOLO พื้นฐาน)
สิ่งที่ต้องศึกษาเพิ่มเพื่อให้ระบบใช้งานได้จริงโดย **ไม่ยิง API ซ้ำซ้อนจนโควต้าเต็ม**:

1. **Object Tracking (`ByteTrack` ใน Ultralytics YOLO):**
   * **Keywords:** `ultralytics model.track persist=True`, `ByteTrack track_id`
   * ใช้หมายเลข `track_id` ประจำตัวรถแต่ละคันที่วิ่งผ่านกล้อง เพื่อเช็กว่าคันนี้เคยส่งรูปไปอ่านทะเบียนแล้วหรือยัง (ป้องกันการส่งรูปรถจอดติดไฟแดงคันเดิมซ้ำๆ)
2. **การตัดภาพเฉพาะจุด (Image Cropping ด้วย NumPy / OpenCV):**
   * **Keywords:** `OpenCV crop bounding box numpy`, `cv2.imencode jpg bytes`
   * นำพิกัด `[x1, y1, x2, y2]` จาก YOLO มาตัดเฉพาะกรอบรถก่อนส่งให้ Vision API ช่วยให้อ่านป้ายทะเบียนแม่นขึ้นและส่งไฟล์เร็วขึ้น

---

### หมวดที่ 3: Vision AI API แบบบังคับโครงสร้างข้อมูล (Structured Outputs)
* **Structured JSON Output (`google-genai` SDK + `Pydantic`):**
  * **Keywords:** `Gemini API structured output python pydantic`, `response_schema`
  * บังคับให้ Gemini ตอบกลับเป็น JSON ที่มีคีย์ตรงตามคลาส `BaseModel` 100% (เช่น สีรถ, ประเภทรถ, เลขทะเบียน, ลักษณะบุคคล) และตั้งเงื่อนไขให้ตอบ `null` หากภาพเบลอจนอ่านป้ายไม่ชัด

---

### หมวดที่ 4: Backend (FastAPI) + WebSocket + การออกแบบตาราง SQLite
1. **การรับไฟล์ภาพและแก้ปัญหา CORS ใน FastAPI:**
   * **Keywords:** `FastAPI UploadFile`, `FastAPI CORSMiddleware`
   * *สำคัญมาก:* เซิร์ฟเวอร์ Vite หน้าบ้านมักรันที่พอร์ต `localhost:5173` ส่วน FastAPI รันที่ `localhost:8000` (คนละพอร์ตกัน) จึงต้องเปิด `CORSMiddleware` ใน FastAPI เสมอเพื่อให้คุยกันได้
2. **FastAPI WebSockets (`ConnectionManager` Pattern):**
   * **Keywords:** `FastAPI WebSocket broadcast ConnectionManager`
   * ใช้กระจาย JSON แจ้งเตือนไปยังหน้าจอ Monitor ทุกจอที่เปิดค้างอยู่ทันทีที่เจอรถเป้าหมาย
3. **การออกแบบ SQLite สำหรับเก็บพิกัดและเวลา (Geo-temporal Logs):**
   * ออกแบบ 3 ตารางหลัก: `cameras` (พิกัดกล้อง), `watchlist` (เป้าหมายเฝ้าระวัง), และ `detections` (ประวัติการพบเห็น)
   * ศึกษาการเขียน SQL `JOIN` และ `ORDER BY timestamp ASC` เพื่อดึงลำดับพิกัด `(lat, lng)` ของรถเป้าหมายไปให้ Leaflet วาดเส้นทางบนแผนที่

---

## 4. ลำดับการศึกษาควบคู่โจทย์ซ้อมมือ 4 ขั้นตอน (Mini-Labs)

> [!TIP]
> แนะนำให้ลง **Node.js (เวอร์ชัน LTS)** ติดเครื่องไว้ก่อนเริ่มขั้นที่ 1 เพื่อใช้งานคำสั่ง `npm` และ `Vite` ครับ

1. **ขั้นที่ 1 — หัดขึ้นโปรเจกต์ Vite + TS + วาดแผนที่ Leaflet (~1–2 วัน)**
   * รันคำสั่งสร้างโปรเจกต์ `vanilla-ts` ลงไลบรารี `leaflet` และ `@types/leaflet` (อย่าลืม `import 'leaflet/dist/leaflet.css'`)
   * ซ้อมสร้าง `interface CameraPoint` แล้วเขียนปุ่มกดให้ลากเส้นเชื่อมหมุดกล้อง 3 จุดบนแผนที่
2. **ขั้นที่ 2 — ซ้อมดึงภาพจาก `<video>` ด้วย TS ส่งข้ามพอร์ตไปหา FastAPI (~1–2 วัน)**
   * ฝึกใช้ `querySelector<HTMLVideoElement>` และ `<HTMLCanvasElement>` ตัดภาพทุก 2 วินาที ส่งผ่าน `fetch()` ไปยัง FastAPI (`localhost:8000`) เพื่อทดสอบการตั้งค่า CORS และการรับไฟล์
3. **ขั้นที่ 3 — ซ้อมท่อ AI Hybrid ใน Python ล้วน (~1–2 วัน)**
   * เขียนสคริปต์ Python รัน `YOLO.track()` กับคลิปวิดีโอรถวิ่ง ครอปเฉพาะ `track_id` ใหม่ส่งเข้า Gemini API แล้วรับค่ากลับมาเป็น Pydantic JSON
4. **ขั้นที่ 4 — ซ้อมเชื่อม SQLite + Typed WebSocket (~1 วัน)**
   * ให้ FastAPI บันทึกข้อมูลลง SQLite แล้วส่ง JSON ผ่าน WebSocket มาที่หน้าเว็บ TS โดยใช้ `const alert: DetectionAlert = JSON.parse(event.data)` เพื่อเอาพิกัดไปขยับเส้นทางบนแผนที่อัตโนมัติ
