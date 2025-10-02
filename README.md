# 🏋️ Exercise Detection with MediaPipe + RandomForest (ONNX)

This project demonstrates an end-to-end **exercise classification system** that detects and classifies exercises from video input. It leverages **MediaPipe Pose** for landmark extraction and a **RandomForest classifier** (exported to ONNX) for prediction.  

- **Model:** RandomForest classifier trained on body pose landmarks, exported as `randomforest.onnx`  
- **Backend:** FastAPI serving the ONNX model with inference via onnxruntime and OpenCV for video rendering  
- **Frontend:** React app for uploading and visualizing annotated exercise videos  
- **Deployment:** Fully containerized with Docker and orchestrated using Docker Compose  

---

## 📂 Project Structure (Highlighting main folders/ files)  
```bash
.
├── API/                     # FastAPI backend
│   └── model/
│       └── randomforest.onnx
│   ├── Dockerfile
│   ├── main.py              # API code
|   ├── training.ipynb       # Notebook for model training 
│   └── requirements.txt
│
├── frontend/                # React frontend
│   ├── Dockerfile
│   ├── nginx.conf           # Reverse proxy config
│   ├── src/
│   └── App.jsx
│
├── docker-compose.yml       # Multi-service setup
└── README.md
```

## 📊 Training

The RandomForest classifier was trained on pose landmarks extracted from MediaPipe.

**Dataset generation**:

- MediaPipe Pose extracts (x, y, z, visibility) values for each landmark.
- Landmarks are flattened into a row per frame and labeled with the corresponding exercise class.
- Data is stored in data.csv.

**Model info**:

- RandomForest Classifier with 100 estimators.
- Pipeline includes StandardScaler for normalization.
- Exported to ONNX using skl2onnx.
- Model predicts between 3 exercises, **lat pulldown, bicep curl and tricep extension.**

**Training snippet**:
```python
# Model training
model = make_pipeline(StandardScaler(), RandomForestClassifier(n_estimators=100, random_state=42))
model.fit(x_train, y_train)

#ONNX export
onnx_model = convert_sklearn(model, initial_types=[('input', FloatTensorType([None, num_coordinates * 4]))])
with open("randomforest.onnx", "wb") as f:
    f.write(onnx_model.SerializeToString())
```
---

## ▶️ Running the Project

**1. Clone the repository**
```bash
git clone https://github.com/your-username/Pose-Estimation.git
cd Pose-Estimation
```

**2. Build and run with Docker Compose**
```bash
docker-compose up --build
```

**3. Access the frontend**
```bash
👉 http://localhost:90
```

## 🌐 API Endpoint

**POST /predict**

- **Input**: Video file (multipart/form-data)
- **Output**: Annotated video (.mp4) with detected exercise class displayed

## 🛠 Tech Stack

- **Backend**: FastAPI, MediaPipe, ONNX Runtime, OpenCV, NumPy
- **Frontend**: React, TailwindCSS, Typewriter-effect
- **Modeling**: scikit-learn, skl2onnx
- **Proxy**: Nginx
