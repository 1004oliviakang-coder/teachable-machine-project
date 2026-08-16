import requests
import sys
import os

def test_prediction(image_path, api_key, url="http://localhost:8000/predict"):
    if not os.path.exists(image_path):
        print(f"Error: File {image_path} not found.")
        return

    headers = {
        "access_token": api_key
    }

    with open(image_path, "rb") as f:
        files = {"file": f}
        try:
            response = requests.post(url, headers=headers, files=files)
            if response.status_code == 200:
                print("Prediction Success!")
                print(response.json())
            else:
                print(f"Error {response.status_code}: {response.text}")
        except Exception as e:
            print(f"Failed to connect to API: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python test_api.py <image_path> <api_key> [api_url]")
    else:
        img_path = sys.argv[1]
        key = sys.argv[2]
        api_url = sys.argv[3] if len(sys.argv) > 3 else "http://localhost:8000/predict"
        test_prediction(img_path, key, api_url)
