from minio import Minio
from minio.error import S3Error
from dotenv import load_dotenv
import os, zipfile, glob

DOWNLOADS_DIR = "./downloads"
EXTRACTED_DIR = "./extracted"
BUCKET_NAME = os.getenv("BUCKET_NAME", "my-bucket")

def initialize_minio_client() -> Minio:
    # Initialize MinIO client
    endpoint = os.getenv("AWS_ENDPOINT_URL", "localhost:9000")
    access_key = os.getenv("AWS_ACCESS_KEY_ID", "admin")
    secret_key = os.getenv("AWS_SECRET_ACCESS_KEY", "changeme123")
    secure = os.getenv("AWS_SECURE", "false").lower() == "true" 
    minio_client = Minio(
        endpoint=endpoint,
        access_key=access_key,
        secret_key=secret_key,
        secure=secure
    )
    return minio_client

def download_files(client) -> None:
    # Ensure bucket exists
    if not client.bucket_exists(BUCKET_NAME):
        print(f"Bucket '{BUCKET_NAME}' not exists.")
    else:
        objects = client.list_objects(BUCKET_NAME, recursive=True)
        for obj in objects:
            object_name = obj.object_name
            download_path = f"./downloads/{object_name}"

            os.makedirs(os.path.dirname(download_path), exist_ok=True)
            try:
                client.fget_object(BUCKET_NAME, object_name, download_path)
                print(f"Downloaded '{object_name}' to '{download_path}'")
            except S3Error as e:
                print(f"Error downloading '{object_name}': {e}")

def extract_files() -> None:
    for root, _, files in os.walk(DOWNLOADS_DIR):
        for file in files:
            if file.endswith(".zip"):
                file_path = os.path.join(root, file)
                if zipfile.is_zipfile(file_path):
                    with zipfile.ZipFile(file_path, 'r') as zip_ref:
                        extract_path = os.path.join(EXTRACTED_DIR, os.path.relpath(root, DOWNLOADS_DIR))
                        print(f"Extracting '{file_path}' to '{extract_path}'")
                        os.makedirs(extract_path, exist_ok=True)
                        zip_ref.extractall(extract_path)
                        zip_ref.close()
                        print(f"Extracted '{file_path}' to '{extract_path}'")



def main():
    load_dotenv() 
    client = initialize_minio_client()
    download_files(client)
    extract_files()



if __name__ == "__main__":
    main()