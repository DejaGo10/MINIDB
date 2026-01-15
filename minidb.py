# MiniDB - A Simplified Relational Database Management System
# Implements: CREATE TABLE, INSERT INTO, SELECT * FROM
# Uses: 4KB pages, B+ Tree indexing, binary serialization

import os
import struct

PAGE_SIZE = 4096  # 4KB fixed-size pages

# ==================== STORAGE ENGINE ====================
class Pager:
    # Handles reading/writing 4KB pages to disk
    
    def __init__(self, filename):
        self.filename = filename
        # Create file if it doesn't exist
        if not os.path.exists(filename):
            open(filename, 'wb').close()
        self.file = open(filename, 'r+b')  # Read/write binary mode
        self.file.seek(0, 2)  # Move to end
        self.file_length = self.file.tell()
        self.num_pages = self.file_length // PAGE_SIZE
    
    def read_page(self, page_num):
        # Read a 4KB page from disk
        self.file.seek(page_num * PAGE_SIZE)
        data = self.file.read(PAGE_SIZE)
        if len(data) < PAGE_SIZE:
            data += b'\x00' * (PAGE_SIZE - len(data))
        return data
    
    def write_page(self, page_num, data):
        # Write a 4KB page to disk
        if len(data) < PAGE_SIZE:
            data += b'\x00' * (PAGE_SIZE - len(data))
        self.file.seek(page_num * PAGE_SIZE)
        self.file.write(data[:PAGE_SIZE])
        self.file.flush()
        if page_num >= self.num_pages:
            self.num_pages = page_num + 1
    
    def close(self):
        self.file.close()


# ==================== B+ TREE INDEX ====================
class BTreeNode:
    # Simple B+ Tree node for primary key lookups
    
    def __init__(self):
        self.keys = []      # Primary keys (integers)
        self.values = []    # Row data (for leaf nodes)
        self.is_leaf = True
    
    def insert(self, key, value):
        # Insert key-value pair into the B+ Tree (simplified leaf-only)
        # Find correct position to maintain sorted order
        i = 0
        while i < len(self.keys) and self.keys[i] < key:
            i += 1
        self.keys.insert(i, key)
        self.values.insert(i, value)
    
    def search(self, key):
        # Search for a key and return its value
        for i, k in enumerate(self.keys):
            if k == key:
                return self.values[i]
        return None
    
    def get_all(self):
        # Traverse and return all key-value pairs (for SELECT *)
        return list(zip(self.keys, self.values))


# ==================== TABLE & DATABASE ====================
class Table:
    # Represents a database table with schema and B+ Tree index
    
    def __init__(self, name, columns):
        self.name = name
        self.columns = columns  # List of (col_name, col_type)
        self.btree = BTreeNode()
        self.next_id = 1  # Auto-increment primary key
    
    def _row_size(self):
        # Calculate the byte size of a row
        size = 4  # ID
        for col_name, col_type in self.columns[1:]:
            if col_type == 'INT':
                size += 4
            elif col_type == 'TEXT':
                size += 50
        return size
    
    def serialize_row(self, values):
        # Convert row data to bytes for disk storage
        data = struct.pack('I', values[0])  # Pack ID (4 bytes)
        for i, (col_name, col_type) in enumerate(self.columns[1:], 1):
            if col_type == 'INT':
                data += struct.pack('i', values[i])
            elif col_type == 'TEXT':
                text = values[i][:50].ljust(50)  # Fixed 50 char text
                data += text.encode('utf-8')
        return data
    
    def deserialize_row(self, data):
        # Convert bytes back to row data
        values = []
        offset = 0
        values.append(struct.unpack('I', data[offset:offset+4])[0])
        offset += 4
        for col_name, col_type in self.columns[1:]:
            if col_type == 'INT':
                values.append(struct.unpack('i', data[offset:offset+4])[0])
                offset += 4
            elif col_type == 'TEXT':
                text = data[offset:offset+50].decode('utf-8').rstrip()
                values.append(text)
                offset += 50
        return values
    
    def insert(self, values):
        # Insert a new row with auto-generated ID
        row_id = self.next_id
        self.next_id += 1
        full_row = [row_id] + list(values)
        row_bytes = self.serialize_row(full_row)
        self.btree.insert(row_id, row_bytes)
        return row_id
    
    def select_all(self):
        # Return all rows from the table
        rows = []
        for key, data in self.btree.get_all():
            rows.append(self.deserialize_row(data))
        return rows


class Database:
    # Main database class managing tables and persistence
    
    def __init__(self, db_file):
        self.db_file = db_file
        self.pager = Pager(db_file)
        self.tables = {}
        self._load_from_disk()  # Load saved data on startup
    
    def _load_from_disk(self):
        # Load all tables and rows from disk
        if self.pager.num_pages == 0:
            return
        # Page 0 = metadata (table count + table schemas)
        meta = self.pager.read_page(0)
        num_tables = struct.unpack('I', meta[0:4])[0]
        offset = 4
        for _ in range(num_tables):
            name_len = struct.unpack('I', meta[offset:offset+4])[0]
            offset += 4
            name = meta[offset:offset+name_len].decode('utf-8')
            offset += name_len
            num_cols = struct.unpack('I', meta[offset:offset+4])[0]
            offset += 4
            columns = []
            for _ in range(num_cols):
                col_name_len = struct.unpack('I', meta[offset:offset+4])[0]
                offset += 4
                col_name = meta[offset:offset+col_name_len].decode('utf-8')
                offset += col_name_len
                col_type_len = struct.unpack('I', meta[offset:offset+4])[0]
                offset += 4
                col_type = meta[offset:offset+col_type_len].decode('utf-8')
                offset += col_type_len
                columns.append((col_name, col_type))
            next_id = struct.unpack('I', meta[offset:offset+4])[0]
            offset += 4
            table = Table(name, columns)
            table.next_id = next_id
            self.tables[name] = table
        # Load rows from page 1 onwards
        loaded_ids = {name: set() for name in self.tables}
        for page_num in range(1, self.pager.num_pages):
            page = self.pager.read_page(page_num)
            tname_len = struct.unpack('I', page[0:4])[0]
            if tname_len == 0:
                continue
            tname = page[4:4+tname_len].decode('utf-8')
            if tname in self.tables:
                table = self.tables[tname]
                row_data = page[4+tname_len:4+tname_len+table._row_size()]
                row = table.deserialize_row(row_data)
                if row[0] not in loaded_ids[tname]:  # Avoid duplicates
                    table.btree.insert(row[0], row_data)
                    loaded_ids[tname].add(row[0])
        # Ensure next_id is correct (max ID + 1)
        for name, table in self.tables.items():
            if table.btree.keys:
                table.next_id = max(table.btree.keys) + 1
    
    def _save_metadata(self):
        # Save table schemas to page 0
        data = struct.pack('I', len(self.tables))
        for name, table in self.tables.items():
            data += struct.pack('I', len(name)) + name.encode('utf-8')
            data += struct.pack('I', len(table.columns))
            for col_name, col_type in table.columns:
                data += struct.pack('I', len(col_name)) + col_name.encode('utf-8')
                data += struct.pack('I', len(col_type)) + col_type.encode('utf-8')
            data += struct.pack('I', table.next_id)
        self.pager.write_page(0, data)
    
    def _save_row(self, table, row_bytes):
        # Save a single row to a new page
        page_num = self.pager.num_pages if self.pager.num_pages > 0 else 1
        data = struct.pack('I', len(table.name)) + table.name.encode('utf-8') + row_bytes
        self.pager.write_page(page_num, data)
    
    def execute(self, sql):
        # Parse and execute SQL commands
        sql = sql.strip()
        
        # CREATE TABLE name (col1 TYPE, col2 TYPE, ...)
        if sql.upper().startswith('CREATE TABLE'):
            return self._create_table(sql)
        
        # INSERT INTO name VALUES (val1, val2, ...)
        elif sql.upper().startswith('INSERT INTO'):
            return self._insert_into(sql)
        
        # SELECT * FROM name
        elif sql.upper().startswith('SELECT'):
            return self._select_from(sql)
        
        # SHOW TABLES
        elif sql.upper() == 'SHOW TABLES':
            return self._show_tables()
        
        else:
            return "Error: Unknown command"
    
    def _show_tables(self):
        # Handle SHOW TABLES command
        if not self.tables:
            return "No tables found."
        result = "Tables:\n"
        for name, table in self.tables.items():
            cols = ", ".join(f"{c[0]} {c[1]}" for c in table.columns)
            result += f"  - {name} ({cols})\n"
        return result
    
    def _create_table(self, sql):
        # Handle CREATE TABLE command
        # Parse: CREATE TABLE name (col1 TYPE, col2 TYPE)
        parts = sql.split('(', 1)
        name = parts[0].split()[2].strip()
        cols_str = parts[1].rstrip(')')
        
        columns = [('id', 'INT')]  # Auto primary key
        for col in cols_str.split(','):
            col_parts = col.strip().split()
            columns.append((col_parts[0], col_parts[1].upper()))
        
        self.tables[name] = Table(name, columns)
        self._save_metadata()  # Save to disk
        return f"Table '{name}' created."
    
    def _insert_into(self, sql):
        # Handle INSERT INTO command
        # Parse: INSERT INTO name VALUES (v1, v2, ...)
        parts = sql.split('VALUES', 1)
        name = parts[0].split()[2].strip()
        vals_str = parts[1].strip().strip('()')
        
        if name not in self.tables:
            return f"Error: Table '{name}' not found."
        
        table = self.tables[name]
        values = []
        for i, val in enumerate(vals_str.split(',')):
            val = val.strip().strip("'\"")
            col_type = table.columns[i + 1][1]  # Skip ID column
            if col_type == 'INT':
                values.append(int(val))
            else:
                values.append(val)
        
        row_id = table.insert(values)
        self._save_row(table, table.btree.values[-1])  # Save row to disk
        self._save_metadata()  # Update next_id
        return f"Inserted row with id={row_id}"
    
    def _select_from(self, sql):
        # Handle SELECT * FROM command
        # Parse: SELECT * FROM name
        parts = sql.split()
        name = parts[3]
        
        if name not in self.tables:
            return f"Error: Table '{name}' not found."
        
        table = self.tables[name]
        rows = table.select_all()
        
        if not rows:
            return "No rows found."
        
        # Format output
        col_names = [c[0] for c in table.columns]
        result = " | ".join(col_names) + "\n"
        result += "-" * len(result) + "\n"
        for row in rows:
            result += " | ".join(str(v) for v in row) + "\n"
        return result
    
    def close(self):
        self.pager.close()


# ==================== COMMAND-LINE INTERFACE ====================
def main():
    # CLI for MiniDB
    import sys
    print("MiniDB v1.0 - A Simple Database Engine")
    print("Commands: CREATE TABLE, INSERT INTO, SELECT * FROM, SHOW TABLES")
    print("Type 'exit' to quit.\n")
    
    # Use database file in same directory as script
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "minidb.dat")
    db = Database(db_path)
    
    while True:
        try:
            sql = input("minidb> ").strip()
            if sql.lower() == 'exit':
                db.close()
                print("Goodbye!")
                break
            if sql:
                result = db.execute(sql)
                print(result)
        except KeyboardInterrupt:
            db.close()
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()