# CLAUDE.md — Repository Overview

This file provides guidance for AI assistants working with this repository.

---

## Repository Purpose

This is a **big-data / data-engineering training dataset repository**. It contains raw, structured datasets in multiple formats (CSV, JSON, SQL, TSV, compressed archives) that are used to practice data pipelines, SQL queries, Hadoop/Spark jobs, and analytics workflows. There is no application source code — the repository is purely data.

---

## Directory Structure

```
/home/user/data/
├── retail_db/                  # Retail e-commerce data (plain CSV, no header)
│   ├── orders/part-00000       # Orders: order_id, order_date, customer_id, status
│   ├── order_items/part-00000  # Items: item_id, order_id, product_id, qty, subtotal, price
│   ├── customers/part-00000    # Customers: id, first, last, maskedfields, address, city, state, zip
│   ├── products/part-00000     # Products: id, category_id, name, desc, price, image_url
│   ├── categories/part-00000   # Categories: id, department_id, category_name
│   └── departments/part-00000  # Departments: id, department_name
│
├── retail_db_json/             # Same retail dataset in JSON format (one record per line)
│   ├── categories/
│   ├── customers/
│   ├── departments/
│   ├── order_items/
│   ├── orders/
│   └── products/
│
├── hr_db/                      # HR Oracle-style dataset (pipe-delimited or tab-delimited)
│   ├── employees/part-00000.csv  # emp_id, first, last, email, phone, hire_date, job_id, salary, commission, mgr_id, dept_id
│   ├── departments/            # dept_id, dept_name, mgr_id, location_id
│   ├── jobs/                   # job_id, job_title, min_salary, max_salary
│   ├── job_history/            # emp_id, start_date, end_date, job_id, dept_id
│   ├── locations/              # location_id, street, postal, city, state, country_id
│   ├── countries/              # country_id, country_name, region_id
│   ├── regions/                # region_id, region_name
│   └── emp_details_view/       # Denormalised employee view
│
├── hr/
│   └── hr_mysql.sql            # MySQL DDL: CREATE TABLE + ALTER TABLE for full HR schema
│
├── electionresults/
│   └── ls2014.tsv              # 2014 Indian Lok Sabha election results (TSV with header)
│
├── lca/                        # US Labor Condition Applications (gzipped CSVs)
│   ├── LCA_FY2010.csv.gz
│   ├── LCA_FY2011.csv.gz
│   ├── LCA_FY2012.csv.gz
│   └── LCA_FY2013.csv.gz
│
├── nyse/
│   ├── companylist_noheader.csv  # NYSE company listings without header row
│   └── nyse_data.tar.gz          # Compressed NYSE historical price data
│
└── cards/
    ├── deckofcards.txt           # Standard 52-card deck
    ├── largedeck.txt.gz          # Larger card dataset (compressed)
    └── smalldecks/
        ├── deckofcards.txt
        └── deckofcards.tar.gz
    └── zippeddecks/
        ├── zippeddeck.txt.gz
        └── zippeddeck.tar
```

---

## Dataset Schemas

### retail_db (CSV, no header row)

| Table        | Columns (positional)                                                                              |
|--------------|---------------------------------------------------------------------------------------------------|
| orders       | order_id, order_date, customer_id, order_status                                                   |
| order_items  | order_item_id, order_item_order_id, order_item_product_id, order_item_quantity, order_item_subtotal, order_item_product_price |
| customers    | customer_id, customer_fname, customer_lname, customer_email(masked), customer_password(masked), customer_street, customer_city, customer_state, customer_zipcode |
| products     | product_id, product_category_id, product_name, product_description, product_price, product_image |
| categories   | category_id, category_department_id, category_name                                               |
| departments  | department_id, department_name                                                                    |

### hr_db (tab/space delimited, no header)

| Table            | Key Columns                                                                              |
|------------------|------------------------------------------------------------------------------------------|
| employees        | employee_id, first_name, last_name, email, phone_number, hire_date, job_id, salary, commission_pct, manager_id, department_id |
| departments      | department_id, department_name, manager_id, location_id                                  |
| jobs             | job_id, job_title, min_salary, max_salary                                                |
| locations        | location_id, street_address, postal_code, city, state_province, country_id              |
| countries        | country_id, country_name, region_id                                                      |
| regions          | region_id, region_name                                                                   |
| job_history      | employee_id, start_date, end_date, job_id, department_id                                 |

Full DDL (including constraints and indexes) is in `hr/hr_mysql.sql`.

### electionresults/ls2014.tsv (TSV with header)

Columns: `state`, `constituency`, `candidate_name`, `sex`, `age`, `category`, `partyname`, `partysymbol`, `general`, `postal`, `total`, `pct_of_total_votes`, `pct_of_polled_votes`, `totalvoters`

---

## File Formats & Conventions

| Pattern | Format | Notes |
|---|---|---|
| `retail_db/*/part-00000` | CSV, no header | Hadoop MapReduce output format |
| `retail_db_json/*/part-r-*` | JSON Lines (one JSON object per line) | Hadoop streaming output |
| `hr_db/employees/part-00000.csv` | Tab-separated, no header | Oracle HR sample data |
| `hr_db/*/part-m-*` | Space/tab delimited | Sqoop import output |
| `*.tsv` | Tab-separated, has header | Standard TSV |
| `*.sql` | MySQL DDL | Schema definitions only (no INSERT data) |
| `*.gz` | gzip compressed | Decompress with `gunzip` or `zcat` |
| `*.tar.gz` | gzip-compressed tar | Decompress with `tar -xzf` |
| `*.tar` | uncompressed tar | Decompress with `tar -xf` |

---

## Common Data Operations

### Reading CSV data with pandas

```python
import pandas as pd

# retail_db — no headers, assign column names manually
orders = pd.read_csv(
    'retail_db/orders/part-00000',
    header=None,
    names=['order_id', 'order_date', 'customer_id', 'order_status']
)
orders['order_date'] = pd.to_datetime(orders['order_date'])

order_items = pd.read_csv(
    'retail_db/order_items/part-00000',
    header=None,
    names=['order_item_id', 'order_item_order_id', 'order_item_product_id',
           'order_item_quantity', 'order_item_subtotal', 'order_item_product_price']
)
```

### Reading HR employees

```python
employees = pd.read_csv(
    'hr_db/employees/part-00000.csv',
    sep='\t',
    header=None,
    names=['employee_id', 'first_name', 'last_name', 'email', 'phone_number',
           'hire_date', 'job_id', 'salary', 'commission_pct', 'manager_id', 'department_id']
)
```

### Reading election results

```python
election = pd.read_csv('electionresults/ls2014.tsv', sep='\t')
```

### Decompressing LCA data

```python
import pandas as pd
lca = pd.read_csv('lca/LCA_FY2013.csv.gz', compression='gzip')
```

---

## Git History & Branch Conventions

- Default branch: `master`
- Feature/AI branches follow the pattern: `claude/<task-id>-<session-suffix>`
- Commits are small and descriptive (e.g., `"hr_db added"`, `"Retail DB in JSON format"`)
- No CI/CD pipelines, no test suite — this is a pure data repository

---

## Key Relationships (retail_db)

```
departments ──< categories ──< products ──< order_items >── orders >── customers
```

- A **department** has many **categories**
- A **category** has many **products**
- An **order** belongs to one **customer** and has many **order_items**
- Each **order_item** references one **product**

---

## Key Relationships (hr_db)

```
regions ──< countries ──< locations ──< departments ──< employees
jobs ──< employees
employees (self-ref: manager_id → employee_id)
employees ──< job_history
```

---

## Conventions for AI Assistants

1. **No build system** — there is no `Makefile`, `package.json`, or any build/test runner. Do not attempt to run tests or builds.
2. **No application code** — all files are data files. Scripts or notebooks should be created in the repo root or a new `scripts/` directory.
3. **Header presence varies** — always check whether a file has a header row before loading. `retail_db` files have **no header**; `ls2014.tsv` **has a header**.
4. **Hadoop output naming** — files named `part-00000`, `part-m-00000`, `part-r-00000-*` are standard Hadoop/Sqoop output files. Multiple part files in the same directory belong to the same logical table.
5. **Data is immutable** — treat all files as read-only source data. Write derived outputs to separate files/directories.
6. **Compression** — decompress `.gz` and `.tar.gz` files before inspecting if needed; pandas can read `.gz` CSVs directly with `compression='gzip'`.
7. **Branch naming** — always develop on the designated `claude/` branch; never push directly to `master`.
