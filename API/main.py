from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import mediapipe as mp
import numpy as np
import subprocess
import onnxruntime as ort
import os
import base64
import cv2

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        
    allow_credentials=True,
    allow_methods=["*"],          
    allow_headers=["*"],          
)

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

model  = ort.InferenceSession("model/randomforest.onnx")
input_name = model.get_inputs()[0].name

classes = ["Lat pulldown", "Bicep curl", "Tricep extension"]



@app.post("/predict")
async def predict(file : UploadFile = File(...)):
    video = await file.read()
    temp_input_video_path = "/app/temp_input_video_path.mp4"
    with open(temp_input_video_path, "wb") as f:
        f.write(video)

    cap = cv2.VideoCapture(temp_input_video_path)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    fps = cap.get(cv2.CAP_PROP_FPS)
    width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    temp_output_video_path = "/app/temp_output_video_path.mp4"

    print(f"FPS: {fps}, fourcc: {fourcc}, width: {width}, height: {height}, temp_output_video_path: {temp_output_video_path}")

    out = cv2.VideoWriter(temp_output_video_path, fourcc, fps, (width, height))

    with mp_pose.Pose(static_image_mode=True, min_detection_confidence=0.5) as pose:

        while cap.isOpened():

            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame.flags.writeable = False

            results = pose.process(frame)

            frame.flags.writeable = True
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

            if results.pose_landmarks:
                mp_drawing.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

            try:
                pose_list = results.pose_landmarks.landmark
                pose_row = np.array([[landmark.x, landmark.y, landmark.z, landmark.visibility] 
                                    for landmark in pose_list]).flatten().tolist()
                pose_row = np.array([pose_row], dtype=np.float32)

                output = model.run(None, {input_name: pose_row})[0][0]

                box_text = f"Class: {output}"
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 0.8
                font_thickness = 2

                (text_w, text_h), _ = cv2.getTextSize(box_text, font, font_scale, font_thickness)

                x, y = 50, 50  # move away from corner
                cv2.rectangle(frame,
                            (x - 5, y - text_h - 5),
                            (x + text_w + 5, y + 5),
                            (255, 0, 0), cv2.FILLED)

                cv2.putText(frame, box_text, (x, y),
                            font, font_scale, (255, 255, 255),
                            font_thickness, cv2.LINE_AA)

                
            except Exception as e:
                print("Error drawing text:", e)

            out.write(frame)

        cap.release()
        out.release()

        fixed_output_video_path = "/app/fixed_output_video.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-i", temp_output_video_path,
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-movflags", "faststart",
            fixed_output_video_path
        ])

        # Return the browser-compatible video
        return FileResponse(
            fixed_output_video_path,
            media_type="video/mp4"
        )












