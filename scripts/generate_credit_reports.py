#!/usr/bin/env python3
"""
Credit Report File Generator
Generates Philippine credit reporting data files with HD and FT records
"""

import os
import random
import zipfile
import shutil
from datetime import datetime, timedelta
from minio import Minio
from minio.error import S3Error


# MinIO Configuration
MINIO_ENDPOINT = "localhost:9000"
MINIO_ACCESS_KEY = "admin"
MINIO_SECRET_KEY = "changeme123"
BUCKET_NAME = "my-bucket"

# Output directory
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "generated_files")


# Sample data pools
LAST_NAMES = ["DELA CRUZ", "SANTOS", "REYES", "GARCIA", "RODRIGUEZ", "MENDOZA", "TORRES", "FLORES", "GONZALES", "RAMOS"]
FIRST_NAMES_M = ["JUAN", "PEDRO", "JOSE", "MIGUEL", "ANTONIO", "CARLOS", "RAMON", "RICARDO", "EDUARDO", "FERNANDO"]
FIRST_NAMES_F = ["MARIA", "ANA", "ROSA", "CARMEN", "ELENA", "SOFIA", "ISABEL", "CLARA", "LUCIA", "ANGELA"]
MIDDLE_NAMES = ["PABLO", "MARTINEZ", "LOPEZ", "CRUZ", "RIVERA", "GOMEZ", "MORALES", "CASTRO", "DIAZ", "VARGAS"]

CITIES = [
    ("QUEZON CITY", "METRO MANILA", "1100"),
    ("MAKATI CITY", "METRO MANILA", "1200"),
    ("MANILA CITY", "METRO MANILA", "1000"),
    ("CEBU CITY", "CEBU", "6000"),
    ("DAVAO CITY", "DAVAO DEL SUR", "8000"),
    ("CAGAYAN DE ORO", "MISAMIS ORIENTAL", "9000"),
    ("PASIG CITY", "METRO MANILA", "1600"),
    ("TAGUIG CITY", "METRO MANILA", "1630"),
]

EMPLOYMENT_STATUS = ["EMPLOYED", "SELF_EMPLOYED", "BUSINESS_OWNER", "PROFESSIONAL"]

# Banks with their assigned branch codes
BANKS = {
    "BDO_BANK": "BR_BDO_001",
    "METROBANK": "BR_MBT_001",
    "BPI": "BR_BPI_001",
    "SECURITY_BANK": "BR_SBC_001",
    "LANDBANK": "BR_LBP_001",
    "RCBC": "BR_RCBC_001",
    "CHINABANK": "BR_CHB_001",
    "EASTWEST_BANK": "BR_EWB_001",
    "UNIONBANK": "BR_UBP_001"
}

LOAN_TYPES = ["PERSONAL_LOAN", "AUTO_LOAN", "HOME_LOAN", "SALARY_LOAN", "BUSINESS_LOAN"]
CARD_TYPES = ["VISA_CLASSIC", "VISA_GOLD", "VISA_PLATINUM", "MASTERCARD_STANDARD", "MASTERCARD_GOLD", "MASTERCARD_PLATINUM"]


def generate_borrower_id():
    """Generate random borrower ID"""
    return random.randint(10000, 99999)


def generate_account_id():
    """Generate random account ID"""
    return f"ACC{random.randint(100000, 999999)}"


def generate_date(years_ago=5):
    """Generate a random date within the last N years"""
    days_ago = random.randint(0, years_ago * 365)
    return (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")


def generate_birthdate():
    """Generate a random birthdate for adults (18-65 years old)"""
    years_ago = random.randint(18, 65)
    days_ago = years_ago * 365 + random.randint(0, 365)
    return (datetime.now() - timedelta(days=days_ago)).strftime("%Y%m%d")


def generate_id_record():
    """Generate ID (Identification) record"""
    borrower_id = generate_borrower_id()
    gender = random.choice(["M", "F"])
    last_name = random.choice(LAST_NAMES)
    first_name = random.choice(FIRST_NAMES_M if gender == "M" else FIRST_NAMES_F)
    middle_name = random.choice(MIDDLE_NAMES)
    birthdate = generate_birthdate()
    city, province, zipcode = random.choice(CITIES)
    street = f"{random.randint(1, 999)} {random.choice(['MAIN', 'CENTRO', 'RIZAL', 'BONIFACIO', 'MABINI'])} AVE"
    phone = f"639{random.randint(100000000, 999999999)}"
    email = f"{first_name.lower()}.{last_name.lower().replace(' ', '')}@email.com"

    return borrower_id, f"ID|{borrower_id}|{last_name}|{first_name}|{middle_name}|{birthdate}|{gender}|{street}|{city}|{province}|{zipcode}|PHL|{phone}|{email}"


def generate_bd_record(borrower_id):
    """Generate BD (Borrower Details) record"""
    employment = random.choice(EMPLOYMENT_STATUS)
    company = f"{random.choice(['ACME', 'GLOBAL', 'METRO', 'PHILIPPINE', 'ASIA'])} {random.choice(['CORP', 'INC', 'CORPORATION', 'COMPANY'])}"
    position = random.choice(["MANAGER", "SUPERVISOR", "OFFICER", "SPECIALIST", "ANALYST", "ENGINEER", "ACCOUNTANT"])
    salary = random.choice([25000, 30000, 35000, 40000, 50000, 60000, 75000, 100000])
    civil_status = random.choice(["SINGLE", "MARRIED", "DIVORCED", "WIDOWED"])
    dependents = random.randint(0, 5) if civil_status == "MARRIED" else random.randint(0, 2)

    return f"BD|{borrower_id}|{employment}|{company}|{position}|{salary:.2f}|{civil_status}|{dependents}|Filipino"


def generate_ci_record(borrower_id, account_id, loan_type=None):
    """Generate CI (Credit Information) record"""
    if loan_type is None:
        is_loan = random.choice([True, False])
        if is_loan:
            loan_type = random.choice(LOAN_TYPES)
            card_product = loan_type
            principal_amounts = {"PERSONAL_LOAN": (50000, 500000), "AUTO_LOAN": (300000, 2000000),
                               "HOME_LOAN": (1000000, 5000000), "SALARY_LOAN": (10000, 100000),
                               "BUSINESS_LOAN": (100000, 3000000)}
            principal = random.randint(*principal_amounts.get(loan_type, (50000, 500000)))
            term = random.choice([12, 24, 36, 48, 60, 120, 180, 240]) if "HOME" in loan_type else random.choice([12, 24, 36, 48, 60])
        else:
            loan_type = "CREDIT_CARD"
            card_product = random.choice(CARD_TYPES)
            principal = random.choice([30000, 50000, 75000, 100000, 150000, 200000])
            term = "REVOLVING"
    else:
        card_product = loan_type
        principal = random.randint(50000, 500000)
        term = random.choice([12, 24, 36, 48, 60])

    open_date = generate_date(3)
    bank = random.choice(list(BANKS.keys()))
    status = random.choice(["ACTIVE", "ACTIVE", "ACTIVE", "CLOSED"])  # 75% active

    return loan_type, principal, f"CI|{borrower_id}|{account_id}|{loan_type}|{card_product}|{open_date}|{principal:.2f}|PHP|{term}|MONTHLY|{status}|{bank}"


def generate_cd_records(account_id, months=6):
    """Generate CD (Credit Detail) records for payment history"""
    records = []
    base_amount = random.randint(2000, 20000)
    outstanding = base_amount * random.randint(2, 10)

    for i in range(months):
        month_date = (datetime.now() - timedelta(days=(months-i) * 30)).strftime("%Y-%m")

        # 90% chance of on-time payment
        if random.random() < 0.9:
            amount_due = base_amount
            amount_paid = amount_due
            late_fee = 0.00
            outstanding -= amount_paid
            if outstanding < 0:
                outstanding = 0
            days_late = 0
            status = "PAID"
        else:
            # Late or missed payment
            amount_due = base_amount
            days_late = random.choice([15, 30, 60])
            if days_late > 30:
                amount_paid = 0.00
                status = "UNPAID"
                late_fee = amount_due
                outstanding += late_fee
            else:
                amount_paid = amount_due + (amount_due * 0.02)
                late_fee = amount_due * 0.02
                outstanding = outstanding - amount_due
                status = "LATE"

        records.append(f"CD|{account_id}|{month_date}|{amount_due:.2f}|{amount_paid:.2f}|{late_fee:.2f}|{outstanding:.2f}|{days_late}|{status}")

    return records


def generate_ne_record(borrower_id, account_id):
    """Generate NE (Negative Event) record"""
    event_types = ["LATE_PAYMENT", "MISSED_PAYMENT", "DEFAULT", "WRITE_OFF"]
    event = random.choice(event_types)
    event_date = generate_date(2)
    amount = random.randint(1000, 50000)
    days = random.choice([15, 30, 60, 90, 120])
    status = random.choice(["RESOLVED", "UNRESOLVED", "SETTLED"])

    return f"NE|{borrower_id}|{account_id}|{event}|{event_date}|{amount:.2f}|{days}_DAYS|{status}"


def generate_credit_report(num_borrowers=5, file_number=1, report_date=None):
    """Generate a complete credit report file

    Args:
        num_borrowers: Number of borrowers to generate
        file_number: File sequence number
        report_date: Report date as datetime object (defaults to current date)

    Returns:
        tuple: (report_content, submitting_bank_code) where submitting_bank_code is the branch code
    """
    lines = []
    total_accounts = 0
    total_exposure = 0.0
    delinquent_accounts = 0

    # Use provided date or default to current date
    if report_date is None:
        report_date = datetime.now()

    # Select a random bank as the submitting entity for this file
    submitting_bank = random.choice(list(BANKS.keys()))
    submitting_bank_code = BANKS[submitting_bank]

    # Header
    report_date_str = report_date.strftime("%Y-%m-%d")
    lines.append(f"HD|CREDIT_REPORT|{report_date_str}|PHILIPPINE_CREDIT_BUREAU|V1.0|{file_number:03d}")

    # Generate borrowers
    for _ in range(num_borrowers):
        borrower_id, id_record = generate_id_record()
        lines.append(id_record)
        lines.append(generate_bd_record(borrower_id))

        # Generate 1-3 accounts per borrower
        num_accounts = random.randint(1, 3)
        for _ in range(num_accounts):
            account_id = generate_account_id()
            loan_type, principal, ci_record = generate_ci_record(borrower_id, account_id)
            lines.append(ci_record)
            total_accounts += 1
            total_exposure += principal

            # Generate payment history
            cd_records = generate_cd_records(account_id, months=random.randint(6, 12))
            lines.extend(cd_records)

            # 20% chance of negative event
            if random.random() < 0.2:
                lines.append(generate_ne_record(borrower_id, account_id))
                delinquent_accounts += 1

    # Summary line
    active_accounts = total_accounts - random.randint(0, int(total_accounts * 0.1))
    lines.append(f"SL|TOTAL_BORROWERS|{num_borrowers}|TOTAL_ACCOUNTS|{total_accounts}|TOTAL_EXPOSURE|{total_exposure:.2f}|ACTIVE_ACCOUNTS|{active_accounts}|DELINQUENT_ACCOUNTS|{delinquent_accounts}")

    # Footer
    total_records = len(lines) + 1  # +1 for the footer itself
    lines.append(f"FT|CREDIT_REPORT|{report_date_str}|TOTAL_RECORDS|{total_records}|TOTAL_BORROWERS|{num_borrowers}|TOTAL_ACCOUNTS|{total_accounts}|END_OF_FILE")

    return "\n".join(lines), submitting_bank_code


def create_zip_file(txt_file, zip_file):
    """Create a zip file containing the text file"""
    with zipfile.ZipFile(zip_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.write(txt_file, arcname=os.path.basename(txt_file))


def upload_to_minio(zip_file, branch_code, report_date=None):
    """Upload zip file to MinIO following folder convention: YYYY-MM/BRANCH_CODE/file.zip

    Args:
        zip_file: Path to zip file to upload
        branch_code: Branch code for folder structure
        report_date: Report date as datetime object (defaults to current date)
    """
    try:
        client = Minio(
            MINIO_ENDPOINT,
            access_key=MINIO_ACCESS_KEY,
            secret_key=MINIO_SECRET_KEY,
            secure=False
        )

        # Ensure bucket exists
        if not client.bucket_exists(BUCKET_NAME):
            client.make_bucket(BUCKET_NAME)

        # Create folder path: YYYY-MM/BRANCH_CODE/file.zip
        if report_date is None:
            report_date = datetime.now()
        year_month = report_date.strftime("%Y-%m")
        object_name = f"{year_month}/{branch_code}/{os.path.basename(zip_file)}"

        # Upload file
        client.fput_object(
            BUCKET_NAME,
            object_name,
            zip_file,
            content_type="application/zip"
        )

        return True, object_name
    except S3Error as e:
        return False, str(e)


def main():
    """Main execution function"""
    print("=" * 70)
    print("Credit Report Generator and Uploader")
    print("=" * 70)
    print()

    # Get user input
    try:
        num_files = int(input("How many credit report files to generate? [1]: ") or "1")
        num_borrowers = int(input("How many borrowers per file? [5]: ") or "5")

        # Get report date (optional)
        date_input = input(f"Report date (YYYY-MM-DD) [{datetime.now().strftime('%Y-%m-%d')}]: ").strip()
        if date_input:
            try:
                report_date = datetime.strptime(date_input, "%Y-%m-%d")
            except ValueError:
                print(f"Invalid date format. Using current date.")
                report_date = datetime.now()
        else:
            report_date = datetime.now()

        upload = input("Upload to MinIO? (y/n) [y]: ").lower() or "y"
    except ValueError:
        print("Invalid input. Using defaults.")
        num_files = 1
        num_borrowers = 5
        report_date = datetime.now()
        upload = "y"

    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print()
    print(f"Generating {num_files} file(s) with {num_borrowers} borrower(s) each...")
    print(f"Report date: {report_date.strftime('%Y-%m-%d')}")
    print()

    uploaded_files = []

    for i in range(1, num_files + 1):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Generate file names
        txt_filename = f"credit_report_{timestamp}_{i:03d}.txt"
        zip_filename = f"credit_report_{timestamp}_{i:03d}.zip"
        txt_path = os.path.join(OUTPUT_DIR, txt_filename)
        zip_path = os.path.join(OUTPUT_DIR, zip_filename)

        # Generate credit report
        print(f"[{i}/{num_files}] Generating {txt_filename}...", end=" ")
        report_content, branch_code = generate_credit_report(num_borrowers, i, report_date)

        # Write to file
        with open(txt_path, 'w') as f:
            f.write(report_content)
        print(f"✓ ({len(report_content)} bytes, branch: {branch_code})")

        # Create zip
        print(f"        Creating {zip_filename}...", end=" ")
        create_zip_file(txt_path, zip_path)
        zip_size = os.path.getsize(zip_path)
        print(f"✓ ({zip_size} bytes)")

        # Upload to MinIO
        if upload == "y":
            print(f"        Uploading to MinIO...", end=" ")
            success, result = upload_to_minio(zip_path, branch_code, report_date)
            if success:
                print(f"✓")
                uploaded_files.append(result)
            else:
                print(f"✗ Error: {result}")

        print()

    # Cleanup generated files after successful upload
    if upload == "y" and uploaded_files:
        print("Cleaning up local files...")
        try:
            shutil.rmtree(OUTPUT_DIR)
            print(f"✓ Removed {OUTPUT_DIR}")
        except Exception as e:
            print(f"✗ Failed to cleanup: {e}")
        print()

    # Summary
    print("=" * 70)
    print("Generation Complete!")
    print("=" * 70)
    print(f"Files generated: {num_files}")
    if upload == "y" and uploaded_files:
        print(f"\nUploaded to MinIO ({BUCKET_NAME}):")
        for file in uploaded_files:
            print(f"  - {file}")
        print(f"\nMinIO Console: http://{MINIO_ENDPOINT.split(':')[0]}:9001")
        print("✓ Local files cleaned up")
    else:
        print(f"Output directory: {OUTPUT_DIR}")
    print()


if __name__ == "__main__":
    main()
