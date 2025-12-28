# Credit Report Generator and Uploader

This folder contains scripts to generate and upload dummy Philippine credit reporting data to MinIO.

## Files

- **generate_credit_reports.py** - Main generator script that creates credit report files with realistic data
- **run_upload.sh** - Shell script wrapper that sets up environment and runs the generator
- **requirements.txt** - Python dependencies
- **RECORD_STRUCTURE.md** - Complete documentation of all record types and field definitions

## Credit Report Record Types

Each generated file contains the following record types following Philippine credit reporting standards:

- **HD** - Header Record (file-level metadata) - 1 per file
- **ID** - Identification Record (borrower identification details)
- **BD** - Borrower Details/Business Details (additional borrower information)
- **CI** - Credit Information Record (account-level information)
- **CD** - Credit Detail Record (monthly payment history/repayment details)
- **NE** - Negative Information Record (defaults, write-offs, etc.)
- **SL** - Subject Line/Summary Line (summary statistics)
- **FT** - Footer/Trailer Record (file-level totals and control data) - 1 per file

**For detailed field definitions and structure, see [RECORD_STRUCTURE.md](RECORD_STRUCTURE.md)**

### File Structure

Each file follows this hierarchical structure:
```
HD (1 Header)
├── ID (Borrower 1)
│   ├── BD (Borrower Details)
│   ├── CI (Account 1)
│   │   └── CD (Payment History)
│   ├── CI (Account 2)
│   │   └── CD (Payment History)
│   └── NE (Negative Events - if any)
├── ID (Borrower 2)
│   └── ...
SL (Summary Line)
FT (1 Footer)
```

## Prerequisites

1. Docker Compose with MinIO running:
   ```bash
   docker-compose up -d
   ```

2. Python 3.x installed on your system

## Usage

### Option 1: Using the shell script (Recommended)

```bash
cd scripts
./run_upload.sh
```

The script will prompt you for:
- Number of credit report files to generate (default: 1)
- Number of borrowers per file (default: 5)
- Report date in YYYY-MM-DD format (default: current date)
- Whether to upload to MinIO (default: yes)

**Notes**:
- Each file is automatically assigned to a random bank (submitting entity), and the bank's branch code is used for the MinIO folder structure
- The report date is used in the HD/FT records and determines the YYYY-MM folder in MinIO

This will:
- Create a virtual environment (if it doesn't exist)
- Install required dependencies
- Generate credit report .txt files with realistic data
- Create a .zip file for each .txt file (1 txt = 1 zip)
- Upload all zip files to MinIO

### Option 2: Manual execution

```bash
cd scripts

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the generator
python3 generate_credit_reports.py

# Deactivate virtual environment
deactivate
```

### Example Output

**Using current date (default)**:
```
How many credit report files to generate? [1]: 3
How many borrowers per file? [5]: 10
Report date (YYYY-MM-DD) [2025-12-27]:
Upload to MinIO? (y/n) [y]: y

Generating 3 file(s) with 10 borrower(s) each...
Report date: 2025-12-27

[1/3] Generating credit_report_20251227_170000_001.txt... ✓ (12456 bytes, branch: BR_BDO_001)
        Creating credit_report_20251227_170000_001.zip... ✓ (3421 bytes)
        Uploading to MinIO... ✓
...
```

**Using custom date**:
```
How many credit report files to generate? [1]: 2
How many borrowers per file? [5]: 5
Report date (YYYY-MM-DD) [2025-12-27]: 2025-11-15
Upload to MinIO? (y/n) [y]: y

Generating 2 file(s) with 5 borrower(s) each...
Report date: 2025-11-15

[1/2] Generating credit_report_20251227_170000_001.txt... ✓ (8234 bytes, branch: BR_MBT_001)
        Creating credit_report_20251227_170000_001.zip... ✓ (2156 bytes)
        Uploading to MinIO... ✓
...
```

Files will be uploaded to `my-bucket/2025-11/BR_MBT_001/` when using the custom date.

## MinIO Configuration

The script uses the following default configuration (from docker-compose.yml):

- **Endpoint**: localhost:9000
- **Access Key**: admin
- **Secret Key**: changeme123
- **Bucket**: my-bucket

### Folder Convention

Files are uploaded following this structure:
```
my-bucket/
└── YYYY-MM/                          (Year-Month of upload)
    └── BRANCH_CODE/                  (Bank branch code - auto-assigned)
        └── credit_report_*.zip       (Report files)
```

**Branch Code Assignment**:

Each file is randomly assigned to one of the following banks:

| Bank Name       | Branch Code    |
|----------------|----------------|
| BDO_BANK       | BR_BDO_001     |
| METROBANK      | BR_MBT_001     |
| BPI            | BR_BPI_001     |
| SECURITY_BANK  | BR_SBC_001     |
| LANDBANK       | BR_LBP_001     |
| RCBC           | BR_RCBC_001    |
| CHINABANK      | BR_CHB_001     |
| EASTWEST_BANK  | BR_EWB_001     |
| UNIONBANK      | BR_UBP_001     |

**Example**:
```
my-bucket/
└── 2025-12/
    ├── BR_BDO_001/
    │   ├── credit_report_20251227_143000_001.zip
    │   └── credit_report_20251227_143001_002.zip
    ├── BR_MBT_001/
    │   └── credit_report_20251227_150000_001.zip
    └── BR_BPI_001/
        └── credit_report_20251227_153000_001.zip
```

## Accessing the Files

1. Open MinIO Console: http://localhost:9001
2. Login with credentials (admin/changeme123)
3. Navigate to `my-bucket` > `YYYY-MM` > `BRANCH_CODE`
4. You'll find the uploaded zip files organized by year-month and branch code

## Generated Files

- **Location**: `scripts/generated_files/` (automatically cleaned up after upload)
- **Format**: Each .txt file contains pipe-delimited credit reporting data
- **Compression**: Each .txt file is zipped individually (1 txt = 1 zip)
- **Naming Convention**:
  - Text files: `credit_report_YYYYMMDD_HHMMSS_NNN.txt`
  - Zip files: `credit_report_YYYYMMDD_HHMMSS_NNN.zip`
- **Cleanup**: Local files are automatically deleted after successful upload to MinIO

## Data Features

The generator creates realistic credit reporting data with:

- **Random but realistic** borrower information (names, addresses, contact details)
- **Multiple credit accounts** per borrower (loans and credit cards)
- **Payment history** with 90% on-time payments, 10% late/missed
- **Negative events** (20% chance per account)
- **Various loan types**: Personal, Auto, Home, Salary, Business loans
- **Credit cards**: Visa and Mastercard (Classic, Gold, Platinum)
- **Philippine banks**: BDO, Metrobank, BPI, Security Bank, etc.
- **Proper totals and statistics** in summary and footer records
