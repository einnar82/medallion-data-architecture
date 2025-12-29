from minio import Minio
from minio.error import S3Error
from dotenv import load_dotenv
from pathlib import Path
import os, zipfile, glob
import duckdb


DOWNLOADS_DIR = "./downloads"
EXTRACTED_DIR = "./extracted"
SHARED_DIR = "./shared"
BUCKET_NAME = os.getenv("BUCKET_NAME", "my-bucket")
PARQUET_DIR = "./parquets"
# Record type definitions
SCHEMAS = {
    'ID': ['record_type', 'borrower_id', 'last_name', 'first_name', 'middle_name', 
            'birth_date', 'gender', 'address', 'city', 'province', 'postal_code', 
            'country', 'phone', 'email'],
    'BD': ['record_type', 'borrower_id', 'employment_type', 'employer', 'position', 
            'income', 'marital_status', 'dependents', 'citizenship'],
    'CI': ['record_type', 'borrower_id', 'account_number', 'account_type', 
            'product_type', 'open_date', 'credit_limit', 'currency', 'term', 
            'payment_frequency', 'status', 'bank'],
    'CD': ['record_type', 'account_number', 'payment_date', 'amount_due', 
            'amount_paid', 'late_fee', 'balance', 'days_past_due', 'payment_status'],
    'NE': ['record_type', 'borrower_id', 'account_number', 'event_type', 
            'event_date', 'amount', 'severity', 'resolution_status'],
    'SL': ['record_type', 'metric1', 'value1', 'metric2', 'value2', 'metric3', 
            'value3', 'metric4', 'value4', 'metric5', 'value5'],
}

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

def process_credit_reports(pattern: str = 'some-folder/**/*.txt'):
    con = duckdb.connect(':memory:')  # or 'credit_reports.db' for persistence
    
    # Tune for your scale
    con.execute("""
        SET threads TO 16;
        SET memory_limit = '32GB';
        SET temp_directory = '/tmp/duckdb';
    """)
    
    print("Step 1: Single-pass file read with record type extraction...")
    con.execute(f"""
        CREATE TABLE raw_lines AS
        SELECT 
            filename,
            ROW_NUMBER() OVER (PARTITION BY filename) AS line_number,
            SPLIT_PART(line, '|', 1) AS record_type,
            line AS raw_line
        FROM read_csv(
            '{pattern}',
            delim='\n',
            header=false,
            columns={{'line': 'VARCHAR'}},
            filename=true,
            ignore_errors=true,
            parallel=true
        )
    """)
    
    total_lines = con.execute("SELECT COUNT(*) FROM raw_lines").fetchone()[0]
    print(f"✓ Processed {total_lines:,} lines")
    
    print("\nStep 2: Parsing and exporting to Bronze layer...")
    Path('parquets').mkdir(exist_ok=True)
    
    for record_type, columns in SCHEMAS.items():
        # Generate split logic
        col_selects = []
        for i, col in enumerate(columns):
            col_selects.append(f"SPLIT_PART(raw_line, '|', {i+1}) AS {col}")
        
        # Direct export to parquet (no intermediate table needed)
        con.execute(f"""
            COPY (
                SELECT 
                    filename,
                    line_number,
                    {', '.join(col_selects)}
                FROM raw_lines
                WHERE record_type = '{record_type}'
            )
            TO 'parquets/{record_type.lower()}.parquet' 
            (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 100000)
        """)
        
        count = con.execute(f"""
            SELECT COUNT(*) FROM read_parquet("parquets/{record_type.lower()}.parquet")
        """).fetchone()[0]
        print(f"✓ {record_type}: {count:,} records")
    
    con.close()
    print("\n✅ Complete! Bronze layer ready for Delta Lake ingestion")


def main():
    load_dotenv() 
    client = initialize_minio_client()
    download_files(client)
    extract_files()
    process_credit_reports('./extracted/**/*.txt')



if __name__ == "__main__":
    main()