# Skin Cancer Detection Backend

This is a FastAPI-based backend for the Skin Cancer Detection model, designed to be easily integrated with website builders like Base44.

## Features
- **FastAPI Backend**: High-performance API for image classification.
- **Image Preprocessing**: Automatically resizes and normalizes images for the model.
- **Security**: Simple API Key authentication to protect your endpoint.
- **Easy Deployment**: Compatible with Render, Railway, and Hugging Face Spaces.

## Setup Instructions

### 1. Model and Labels
You need to download your `keras_model.h5` and `labels.txt` files. You can use the provided helper script:
```bash
pip install gdown
python download_model.py
```
Or simply place the files in the root directory of this project.

### 2. Environment Variables
Create a `.env` file in the root directory (you can copy `.env.example`):
```env
API_KEY=your_chosen_secret_key
MODEL_PATH=keras_model.h5
LABELS_PATH=labels.txt
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Locally
```bash
uvicorn main:app --reload
```
The API will be available at `http://localhost:8000`. You can see the interactive documentation at `http://localhost:8000/docs`.

## How to use the API

### Endpoint: `/predict`
- **Method**: `POST`
- **Headers**:
  - `access_token`: your_chosen_secret_key
- **Body**: `file` (Upload the image file)

### Example Response
```json
{
  "predicted_label": "melanoma",
  "confidence": 0.95,
  "all_predictions": [
    {"class": "melanoma", "probability": 0.95},
    {"class": "basal_cell_carcinoma", "probability": 0.03},
    {"class": "squamous_cell_carcinoma", "probability": 0.02}
  ]
}
```

## Deployment

### Deploying to Render
1. Create a new "Web Service" on Render.
2. Connect your GitHub repository.
3. Use the following settings:
   - **Environment**: `Python`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. In the "Environment" tab, add your `API_KEY`.
5. Since the model file is large, it's recommended to include it in your repo or download it during the build process.

## Integration with Base44
In your Base44 app builder, you can set up a "Webhook" or "API Connector" to call your deployed backend URL (e.g., `https://your-app.onrender.com/predict`).
- Ensure you pass the `access_token` in the header.
- Send the user-uploaded image as a file in the POST request.
