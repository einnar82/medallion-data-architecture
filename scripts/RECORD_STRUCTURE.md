# Philippine Credit Report Record Structure

This document describes the structure and field definitions for each record type in the credit reporting format.

## General Format

- **Delimiter**: Pipe character (`|`)
- **Record Identifier**: First field in each record
- **File Structure**: Fixed hierarchical structure with one HD and one FT per file

---

## Record Types

### HD - Header Record

**Purpose**: File-level metadata and control information

**Format**:
```
HD|<report_name>|<report_date>|<bureau_name>|<version>|<file_number>
```

**Fields**:

| Position | Field Name      | Type        | Description                          | Example              |
|----------|----------------|-------------|--------------------------------------|----------------------|
| 1        | Record Type    | String(2)   | Always "HD"                          | HD                   |
| 2        | Report Name    | String(50)  | Name/type of credit report           | CREDIT_REPORT        |
| 3        | Report Date    | Date        | Date of report generation (YYYY-MM-DD)| 2025-12-27          |
| 4        | Bureau Name    | String(50)  | Name of credit bureau                | PHILIPPINE_CREDIT_BUREAU |
| 5        | Version        | String(10)  | Report format version                | V1.0                 |
| 6        | File Number    | String(10)  | Sequential file number               | 001                  |

**Example**:
```
HD|CREDIT_REPORT|2025-12-27|PHILIPPINE_CREDIT_BUREAU|V1.0|001
```

---

### ID - Identification Record

**Purpose**: Borrower identification and contact details

**Format**:
```
ID|<borrower_id>|<last_name>|<first_name>|<middle_name>|<birthdate>|<gender>|<street>|<city>|<province>|<zipcode>|<country>|<phone>|<email>
```

**Fields**:

| Position | Field Name    | Type        | Description                          | Example                    |
|----------|--------------|-------------|--------------------------------------|----------------------------|
| 1        | Record Type  | String(2)   | Always "ID"                          | ID                         |
| 2        | Borrower ID  | Integer     | Unique borrower identifier           | 10001                      |
| 3        | Last Name    | String(50)  | Borrower's family name               | DELA CRUZ                  |
| 4        | First Name   | String(50)  | Borrower's given name                | JUAN                       |
| 5        | Middle Name  | String(50)  | Borrower's middle name               | PABLO                      |
| 6        | Birthdate    | String(8)   | Date of birth (YYYYMMDD)             | 19850615                   |
| 7        | Gender       | String(1)   | M (Male) or F (Female)               | M                          |
| 8        | Street       | String(100) | Street address                       | 123 QUEZON AVE             |
| 9        | City         | String(50)  | City name                            | QUEZON CITY                |
| 10       | Province     | String(50)  | Province/state name                  | METRO MANILA               |
| 11       | Zipcode      | String(10)  | Postal code                          | 1100                       |
| 12       | Country      | String(3)   | ISO country code                     | PHL                        |
| 13       | Phone        | String(20)  | Contact phone number                 | 639171234567               |
| 14       | Email        | String(100) | Email address                        | juan.delacruz@email.com    |

**Example**:
```
ID|10001|DELA CRUZ|JUAN|PABLO|19850615|M|123 QUEZON AVE|QUEZON CITY|METRO MANILA|1100|PHL|639171234567|juan.delacruz@email.com
```

---

### BD - Borrower Details Record

**Purpose**: Additional borrower information including employment and family status

**Format**:
```
BD|<borrower_id>|<employment_status>|<company>|<position>|<salary>|<civil_status>|<dependents>|<nationality>
```

**Fields**:

| Position | Field Name        | Type        | Description                          | Example              |
|----------|------------------|-------------|--------------------------------------|----------------------|
| 1        | Record Type      | String(2)   | Always "BD"                          | BD                   |
| 2        | Borrower ID      | Integer     | Links to ID record                   | 10001                |
| 3        | Employment Status| String(30)  | EMPLOYED, SELF_EMPLOYED, etc.        | EMPLOYED             |
| 4        | Company          | String(100) | Employer name                        | ACME CORPORATION     |
| 5        | Position         | String(50)  | Job title/position                   | IT MANAGER           |
| 6        | Salary           | Decimal     | Monthly gross income                 | 50000.00             |
| 7        | Civil Status     | String(20)  | SINGLE, MARRIED, DIVORCED, WIDOWED   | MARRIED              |
| 8        | Dependents       | Integer     | Number of dependents                 | 2                    |
| 9        | Nationality      | String(50)  | Nationality                          | Filipino             |

**Example**:
```
BD|10001|EMPLOYED|ACME CORPORATION|IT MANAGER|50000.00|MARRIED|2|Filipino
```

---

### CI - Credit Information Record

**Purpose**: Credit account details and current status

**Format**:
```
CI|<borrower_id>|<account_id>|<loan_type>|<product_name>|<open_date>|<principal>|<currency>|<term>|<frequency>|<status>|<bank>
```

**Fields**:

| Position | Field Name    | Type        | Description                          | Example              |
|----------|--------------|-------------|--------------------------------------|----------------------|
| 1        | Record Type  | String(2)   | Always "CI"                          | CI                   |
| 2        | Borrower ID  | Integer     | Links to ID record                   | 10001                |
| 3        | Account ID   | String(20)  | Unique account identifier            | ACC001               |
| 4        | Loan Type    | String(30)  | LOAN or CREDIT_CARD                  | LOAN                 |
| 5        | Product Name | String(50)  | Specific product name                | PERSONAL_LOAN        |
| 6        | Open Date    | Date        | Account opening date (YYYY-MM-DD)    | 2024-01-15           |
| 7        | Principal    | Decimal     | Original loan amount or credit limit | 250000.00            |
| 8        | Currency     | String(3)   | Currency code                        | PHP                  |
| 9        | Term         | String(20)  | Loan term in months or "REVOLVING"   | 60                   |
| 10       | Frequency    | String(20)  | Payment frequency                    | MONTHLY              |
| 11       | Status       | String(20)  | ACTIVE, CLOSED, CHARGED_OFF          | ACTIVE               |
| 12       | Bank         | String(50)  | Financial institution name           | BANK_OF_MANILA       |

**Loan Types**:
- `PERSONAL_LOAN`
- `AUTO_LOAN`
- `HOME_LOAN`
- `SALARY_LOAN`
- `BUSINESS_LOAN`
- `CREDIT_CARD`

**Example**:
```
CI|10001|ACC001|LOAN|PERSONAL_LOAN|2024-01-15|250000.00|PHP|60|MONTHLY|ACTIVE|BANK_OF_MANILA
```

---

### CD - Credit Detail Record

**Purpose**: Monthly payment history and account performance

**Format**:
```
CD|<account_id>|<payment_date>|<amount_due>|<amount_paid>|<late_fee>|<outstanding_balance>|<days_late>|<payment_status>
```

**Fields**:

| Position | Field Name          | Type        | Description                          | Example    |
|----------|---------------------|-------------|--------------------------------------|------------|
| 1        | Record Type         | String(2)   | Always "CD"                          | CD         |
| 2        | Account ID          | String(20)  | Links to CI record                   | ACC001     |
| 3        | Payment Date        | String(7)   | Payment month (YYYY-MM)              | 2024-01    |
| 4        | Amount Due          | Decimal     | Amount due for the period            | 4166.67    |
| 5        | Amount Paid         | Decimal     | Actual amount paid                   | 4166.67    |
| 6        | Late Fee            | Decimal     | Penalties charged                    | 0.00       |
| 7        | Outstanding Balance | Decimal     | Remaining balance after payment      | 245833.33  |
| 8        | Days Late           | Integer     | Number of days payment was late      | 0          |
| 9        | Payment Status      | String(20)  | PAID, LATE, UNPAID, PARTIAL          | PAID       |

**Payment Status Values**:
- `PAID` - Full payment made on time
- `LATE` - Payment made but after due date
- `UNPAID` - No payment made
- `PARTIAL` - Partial payment made

**Example**:
```
CD|ACC001|2024-01|4166.67|4166.67|0.00|245833.33|0|PAID
```

---

### NE - Negative Information Record

**Purpose**: Record defaults, write-offs, and adverse credit events

**Format**:
```
NE|<borrower_id>|<account_id>|<event_type>|<event_date>|<amount>|<duration>|<resolution_status>
```

**Fields**:

| Position | Field Name         | Type        | Description                          | Example           |
|----------|--------------------|-------------|--------------------------------------|-------------------|
| 1        | Record Type        | String(2)   | Always "NE"                          | NE                |
| 2        | Borrower ID        | Integer     | Links to ID record                   | 10001             |
| 3        | Account ID         | String(20)  | Links to CI record                   | ACC001            |
| 4        | Event Type         | String(30)  | Type of negative event               | LATE_PAYMENT      |
| 5        | Event Date         | Date        | Date event occurred (YYYY-MM-DD)     | 2024-01-25        |
| 6        | Amount             | Decimal     | Amount involved                      | 500.00            |
| 7        | Duration           | String(20)  | Duration of delinquency              | 15_DAYS           |
| 8        | Resolution Status  | String(20)  | RESOLVED, UNRESOLVED, SETTLED        | RESOLVED          |

**Event Types**:
- `LATE_PAYMENT` - Payment made after due date
- `MISSED_PAYMENT` - Payment not made
- `DEFAULT` - Account in default status
- `WRITE_OFF` - Account written off by lender
- `CHARGED_OFF` - Account charged off

**Example**:
```
NE|10001|ACC001|LATE_PAYMENT|2024-01-25|500.00|15_DAYS|RESOLVED
```

---

### SL - Summary Line Record

**Purpose**: File-level summary statistics

**Format**:
```
SL|TOTAL_BORROWERS|<count>|TOTAL_ACCOUNTS|<count>|TOTAL_EXPOSURE|<amount>|ACTIVE_ACCOUNTS|<count>|DELINQUENT_ACCOUNTS|<count>
```

**Fields**:

| Position | Field Name           | Type        | Description                          | Example           |
|----------|---------------------|-------------|--------------------------------------|-------------------|
| 1        | Record Type         | String(2)   | Always "SL"                          | SL                |
| 2-3      | Total Borrowers     | Label+Value | Label and count of borrowers         | TOTAL_BORROWERS\|4|
| 4-5      | Total Accounts      | Label+Value | Label and count of accounts          | TOTAL_ACCOUNTS\|8 |
| 6-7      | Total Exposure      | Label+Value | Label and total credit exposure      | TOTAL_EXPOSURE\|4425000.00 |
| 8-9      | Active Accounts     | Label+Value | Label and count of active accounts   | ACTIVE_ACCOUNTS\|8 |
| 10-11    | Delinquent Accounts | Label+Value | Label and count of delinquent accounts| DELINQUENT_ACCOUNTS\|0 |

**Example**:
```
SL|TOTAL_BORROWERS|4|TOTAL_ACCOUNTS|8|TOTAL_EXPOSURE|4425000.00|ACTIVE_ACCOUNTS|8|DELINQUENT_ACCOUNTS|0
```

---

### FT - Footer/Trailer Record

**Purpose**: File-level totals and end-of-file marker

**Format**:
```
FT|<report_name>|<report_date>|TOTAL_RECORDS|<count>|TOTAL_BORROWERS|<count>|TOTAL_ACCOUNTS|<count>|END_OF_FILE
```

**Fields**:

| Position | Field Name        | Type        | Description                          | Example              |
|----------|------------------|-------------|--------------------------------------|----------------------|
| 1        | Record Type      | String(2)   | Always "FT"                          | FT                   |
| 2        | Report Name      | String(50)  | Same as HD record                    | CREDIT_REPORT        |
| 3        | Report Date      | Date        | Same as HD record (YYYY-MM-DD)       | 2025-12-27           |
| 4-5      | Total Records    | Label+Value | Count of all records in file         | TOTAL_RECORDS\|85    |
| 6-7      | Total Borrowers  | Label+Value | Count of borrowers in file           | TOTAL_BORROWERS\|4   |
| 8-9      | Total Accounts   | Label+Value | Count of accounts in file            | TOTAL_ACCOUNTS\|8    |
| 10       | End Marker       | String(11)  | Always "END_OF_FILE"                 | END_OF_FILE          |

**Example**:
```
FT|CREDIT_REPORT|2025-12-27|TOTAL_RECORDS|85|TOTAL_BORROWERS|4|TOTAL_ACCOUNTS|8|END_OF_FILE
```

---

## File Hierarchy

### Structure

```
File
└── HD (Header) - 1 record
    ├── Borrower Group 1
    │   ├── ID (Identification) - 1 record
    │   ├── BD (Borrower Details) - 1 record
    │   ├── Account Group 1
    │   │   ├── CI (Credit Info) - 1 record
    │   │   ├── CD (Credit Details) - N records (payment history)
    │   │   └── NE (Negative Events) - 0 or more records
    │   ├── Account Group 2
    │   │   ├── CI (Credit Info) - 1 record
    │   │   ├── CD (Credit Details) - N records
    │   │   └── NE (Negative Events) - 0 or more records
    │   └── ...
    ├── Borrower Group 2
    │   └── ...
    ├── SL (Summary Line) - 1 record
    └── FT (Footer) - 1 record
```

### Rules

1. **One HD record** per file (first record)
2. **One FT record** per file (last record)
3. **One SL record** per file (before FT)
4. **Each borrower** must have:
   - Exactly 1 ID record
   - Exactly 1 BD record
   - At least 1 CI record (account)
5. **Each account (CI)** must have:
   - At least 1 CD record (payment history)
   - Zero or more NE records (if negative events exist)
6. **Record order** must be maintained:
   - HD → ID → BD → CI → CD → NE → (next account or next borrower) → SL → FT

---

## Data Validation Rules

### Field Constraints

1. **Dates**:
   - Format: `YYYY-MM-DD` for full dates, `YYYY-MM` for months, `YYYYMMDD` for birthdates
   - Must be valid calendar dates

2. **Amounts**:
   - Always decimal with 2 decimal places
   - Non-negative values (except adjustments)

3. **IDs**:
   - Borrower ID: Unique within file
   - Account ID: Unique within file
   - Must be consistent across related records

4. **Status Values**:
   - Must match predefined enumerations
   - Case-sensitive

### Referential Integrity

1. BD records must reference existing ID records (via Borrower ID)
2. CI records must reference existing ID records (via Borrower ID)
3. CD records must reference existing CI records (via Account ID)
4. NE records must reference existing ID and CI records

### File Integrity

1. FT total counts must match actual record counts
2. SL summary values must match calculated values
3. Every file must start with HD and end with FT
4. Record types must appear in correct hierarchical order

---

## Example Complete File

```
HD|CREDIT_REPORT|2025-12-27|PHILIPPINE_CREDIT_BUREAU|V1.0|001
ID|10001|DELA CRUZ|JUAN|PABLO|19850615|M|123 QUEZON AVE|QUEZON CITY|METRO MANILA|1100|PHL|639171234567|juan.delacruz@email.com
BD|10001|EMPLOYED|ACME CORPORATION|IT MANAGER|50000.00|MARRIED|2|Filipino
CI|10001|ACC001|LOAN|PERSONAL_LOAN|2024-01-15|250000.00|PHP|60|MONTHLY|ACTIVE|BANK_OF_MANILA
CD|ACC001|2024-01|4166.67|4166.67|0.00|245833.33|0|PAID
CD|ACC001|2024-02|4166.67|4166.67|0.00|241666.66|0|PAID
CI|10001|ACC002|CREDIT_CARD|VISA_GOLD|2023-08-10|100000.00|PHP|REVOLVING|MONTHLY|ACTIVE|METRO_BANK
CD|ACC002|2024-01|5000.00|5000.00|0.00|15000.00|0|PAID
ID|10002|SANTOS|MARIA|CLARA|19920322|F|456 MAKATI AVE|MAKATI CITY|METRO MANILA|1200|PHL|639189876543|maria.santos@email.com
BD|10002|SELF_EMPLOYED|SANTOS TRADING|BUSINESS_OWNER|80000.00|SINGLE|0|Filipino
CI|10002|ACC003|LOAN|HOME_LOAN|2022-05-20|3000000.00|PHP|240|MONTHLY|ACTIVE|BDO_BANK
CD|ACC003|2024-01|18750.00|18750.00|0.00|2550000.00|0|PAID
NE|10002|ACC003|LATE_PAYMENT|2024-01-25|500.00|15_DAYS|RESOLVED
SL|TOTAL_BORROWERS|2|TOTAL_ACCOUNTS|3|TOTAL_EXPOSURE|3350000.00|ACTIVE_ACCOUNTS|3|DELINQUENT_ACCOUNTS|0
FT|CREDIT_REPORT|2025-12-27|TOTAL_RECORDS|15|TOTAL_BORROWERS|2|TOTAL_ACCOUNTS|3|END_OF_FILE
```

---

## Version History

- **V1.0** (2025-12-27) - Initial format specification
