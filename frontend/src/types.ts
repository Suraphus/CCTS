export interface Vehicle {
    track_id: number;
    label: string;
    confidence: number;
    box: number[];
}

export interface CameraPoint {
    id: string;
    name: string;
    lat: number;
    lng: number;
}

export interface DetectResponse {
    camera_id: string;
    filename: string | null;
    content_type: string | null;
    size_bytes: number;
    received_at: string;
    vehicles: Vehicle[];
    image_width: number;
    image_height: number;
}