import gdown
import os
import sys

def download_file(url, output):
    if not url:
        print(f"No URL provided for {output}, skipping download.")
        return

    try:
        gdown.download(url, output, quiet=False, fuzzy=True)
    except Exception as e:
        print(f"Error downloading {output}: {e}")

if __name__ == "__main__":
    model_url = input("Enter the Google Drive share link for keras_model.h5: ")
    labels_url = input("Enter the Google Drive share link for labels.txt: ")

    download_file(model_url, "keras_model.h5")
    download_file(labels_url, "labels.txt")

    print("\nDownload process finished. If files are missing, check the links and permissions.")
