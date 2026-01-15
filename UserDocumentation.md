# 🗄️ MiniDB User Guide

Welcome to **MiniDB** - your simple, beginner-friendly database!

---

## 📖 What is MiniDB?

MiniDB is a lightweight command-line database that lets you create tables, store data, and retrieve it - all saved to a local file (`minidb.dat`). It uses a small subset of SQL, making it perfect for learning database basics!

---

## 🚀 Getting Started

### Step 1: Run the Program
```bash
python minidb.py
```

### Step 2: You'll See This Prompt
```
MiniDB v1.0 - A Simple Database Engine
Commands: CREATE TABLE, INSERT INTO, SELECT * FROM, SHOW TABLES
Type 'exit' to quit.

minidb>
```

### Step 3: Start Typing Commands!

Type `exit` when you're done. Your data is automatically saved! 💾

---

## 📝 Available Commands

### 1️⃣ SHOW TABLES
**See all your tables at a glance.**

```sql
SHOW TABLES
```

Output:
```
Tables:
  - students (id INT, name TEXT, age INT)
  - products (id INT, title TEXT, price INT)
```

---

### 2️⃣ CREATE TABLE
**Create a new table with columns.**

```sql
CREATE TABLE tableName (column1 TYPE, column2 TYPE, ...)
```

**Supported Types:**
| Type | Description |
|------|-------------|
| `INT` | Whole numbers (e.g., 42, -10) |
| `TEXT` | Text up to 50 characters |

**Example:**
```sql
CREATE TABLE students (name TEXT, age INT)
```

> 💡 **Tip:** Every table automatically gets an `id` column that auto-increments!

---

### 3️⃣ INSERT INTO
**Add a new row to your table.**

```sql
INSERT INTO tableName VALUES (value1, value2, ...)
```

**Examples:**
```sql
INSERT INTO students VALUES ('Rashad', 17)
INSERT INTO students VALUES ('Ali', 17)
INSERT INTO students VALUES ("Cavid", 17)
```

> 💡 **Tip:** Use single `'` or double `"` quotes for text values!

---

### 4️⃣ SELECT * FROM
**View all data in a table.**

```sql
SELECT * FROM tableName
```

**Example:**
```sql
SELECT * FROM students
```

Output:
```
id | name | age
----------------
1 | Rashad | 17
2 | Ali | 17
3 | Cavid | 17
```

---

## 🎯 Quick Example Session

Try this step-by-step:

```sql
CREATE TABLE students (name TEXT, age INT)
INSERT INTO students VALUES ('Cavid', 17)
INSERT INTO students VALUES ('Ali', 17)
SHOW TABLES
SELECT * FROM students
exit
```

Then run `python minidb.py` again and try:
```sql
SHOW TABLES
SELECT * FROM students
```

✨ **Your data is still there!** That's persistence in action.

---

## 💾 How Data is Saved

Your data automatically persists between sessions:

- **Table schemas** are stored in the database file
- **Rows** are saved immediately when you insert them
- **Auto-increment IDs** continue from where they left off

No need to manually save - it's all automatic!

---

## ⚠️ Common Errors & Solutions

| Error | What It Means | Solution |
|-------|---------------|----------|
| `Error: Table 'X' not found.` | The table doesn't exist | Create it first with `CREATE TABLE` |
| `Error: Unknown command` | Command not recognized | Check spelling and syntax |
| `No tables found.` | No tables created yet | Use `CREATE TABLE` to make one |

---

## 🎓 Quick Reference Card

| Command | Description |
|---------|-------------|
| `SHOW TABLES` | List all tables |
| `CREATE TABLE name (col TYPE, ...)` | Create a new table |
| `INSERT INTO name VALUES (...)` | Add a row |
| `SELECT * FROM name` | View all rows |
| `exit` | Quit MiniDB |
