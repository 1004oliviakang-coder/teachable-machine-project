import os
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Security
from fastapi.security.api_key import APIKeyHeader
from PIL import Image
import numpy as np
import tensorflow as tf
import tf_keras
import io
from dotenv import load_dotenv
from contextlib import asynccontextmanager

# Load environment variables
load_dotenv()

# Security setup
API_KEY = os.getenv("API_KEY", "default_secret")
API_KEY_NAME = "access_token"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

async def get_api_key(header_token: str = Security(api_key_header)):
    if header_token == API_KEY:
        return header_token
    raise HTTPException(status_code=403, detail="Could not validate credentials")

# Model and labels setup
MODEL_PATH = os.getenv("MODEL_PATH", "keras_model.h5")
LABELS_PATH = os.getenv("LABELS_PATH", "labels.txt")

model_store = {"model": None, "labels": []}

def load_model_and_labels():
    if not os.path.exists(MODEL_PATH):
        print(f"Error: Model file not found at {MODEL_PATH}")
    else:
        try:
            model_store["model"] = tf_keras.models.load_model(MODEL_PATH, compile=False)
            print(f"Model loaded successfully from {MODEL_PATH}")
        except Exception as e:
            print(f"Failed to load model: {e}")

    if not os.path.exists(LABELS_PATH):
        print(f"Warning: Labels file not found at {LABELS_PATH}")
        model_store["labels"] = ['melanoma', 'basal_cell_carcinoma', 'squamous_cell_carcinoma']
    else:
        try:
            with open(LABELS_PATH, 'r') as f:
                # Teachable Machine labels usually have "Index Name"
                lines = f.readlines()
                processed_labels = []
                for line in lines:
                    parts = line.strip().split(' ', 1)
                    if len(parts) > 1:
                        processed_labels.append(parts[1])
                    else:
                        processed_labels.append(parts[0])
                model_store["labels"] = processed_labels
            print(f"Labels loaded successfully from {LABELS_PATH}: {model_store['labels']}")
        except Exception as e:
            print(f"Failed to load labels: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    load_model_and_labels()
    yield

app = FastAPI(title="Skin Cancer Detection API", lifespan=lifespan)

@app.get("/")
async def root():
    return {"message": "Skin Cancer Detection API is running"}

@app.post("/predict")
async def predict(
    file: UploadFile = File(...),
    api_key: str = Depends(get_api_key)
):
    if model_store["model"] is None:
        # Try loading again if it failed during startup
        load_model_and_labels()
        if model_store["model"] is None:
            raise HTTPException(status_code=500, detail="Model not loaded")

    # Read and preprocess image
    try:
        contents = await file.read()
        img = Image.open(io.BytesIO(contents)).convert('RGB')

        # Teachable Machine standard: 224x224
        H, W = 224, 224
        try:
            inp_shape = model_store["model"].input_shape
            if isinstance(inp_shape, list): inp_shape = inp_shape[0]
            if len(inp_shape) == 4:
                H, W = int(inp_shape[1]), int(inp_shape[2])
        except:
            pass

        img_resized = img.resize((W, H))
        x = np.asarray(img_resized).astype('float32')

        # Teachable Machine normalization: (x / 127.5) - 1
        x = (x / 127.5) - 1
        x = np.expand_dims(x, 0)

        # Predict
        prediction = model_store["model"].predict(x)[0]

        # Build results
        results = []
        labels = model_store["labels"]
        for name, p in zip(labels, prediction):
            results.append({"class": name, "probability": float(p)})

        predicted_index = np.argmax(prediction)

        return {
            "predicted_label": labels[predicted_index] if predicted_index < len(labels) else "unknown",
            "confidence": float(prediction[predicted_index]),
            "all_predictions": results
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing image: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
