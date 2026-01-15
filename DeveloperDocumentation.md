# MiniDB Developer Documentation

## Overview

MiniDB is a simple database that supports:
- `CREATE TABLE` - make a new table
- `INSERT INTO` - add rows
- `SELECT * FROM` - view all rows
- `SHOW TABLES` - list tables

---

## How It Works

### 4 Main Classes

1. **Pager** - Reads/writes 4KB pages to disk file
2. **BTreeNode** - Keeps rows sorted by ID (like a sorted list)
3. **Table** - Stores table name, columns, and row data
4. **Database** - Manages everything, runs SQL commands

---

## File Storage

Data is saved in `minidb.dat` using 4KB pages:

| Page | What's Stored |
|------|---------------|
| Page 0 | Table names, columns, next ID |
| Page 1+ | One row per page |

---

## Data Types

| Type | Size | Example |
|------|------|---------|
| `INT` | 4 bytes | `42`, `-10` |
| `TEXT` | 50 bytes | `'Hello'` |

Every table auto-gets an `id` column (4 bytes).

---

## Row Format

A row is stored as bytes:

```
[ID: 4 bytes][Column1: 4 or 50 bytes][Column2: 4 or 50 bytes]...
```

Example for `students (name TEXT, age INT)`:
```
[id: 4 bytes][name: 50 bytes][age: 4 bytes] = 58 bytes total
```

---

## What Each Command Does

### CREATE TABLE
1. Parse table name and columns
2. Add `id` column automatically
3. Save to page 0

### INSERT INTO
1. Parse values
2. Generate next ID
3. Convert row to bytes
4. Save to new page

### SELECT * FROM
1. Get all rows from memory
2. Convert bytes back to values
3. Print as table

---

## On Startup

When you run MiniDB:
1. Read page 0 → rebuild table schemas
2. Read pages 1+ → load all rows into memory
3. Set next ID = highest ID + 1

---

## Limitations

- No DELETE or UPDATE
- No WHERE clause
- 1 row per page (wastes space)
- B+ Tree is just a sorted list (not a real tree)

---

## File Structure

```
minidb.py
  ├── Pager      - disk read/write
  ├── BTreeNode  - sorted index
  ├── Table      - schema + data
  ├── Database   - SQL execution
  └── main()     - CLI
```
