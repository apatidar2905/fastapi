from sqlalchemy import inspect
from database import engine

# Check existing columns
inspector = inspect(engine)

existing_columns = [
    column["name"]
    for column in inspector.get_columns("students")
]

# New columns to add
new_columns = {
    "email": "VARCHAR(100)",
    "phone": "VARCHAR(15)",
    "gender": "VARCHAR(20)",
    "address": "VARCHAR(200)",
    "college": "VARCHAR(150)",
    "semester": "INTEGER",
    "user_id": "INTEGER REFERENCES users(id)"
}


# Add missing columns
with engine.begin() as connection:

    for column_name, column_type in new_columns.items():

        if column_name not in existing_columns:

            connection.exec_driver_sql(
                f"ALTER TABLE students ADD COLUMN {column_name} {column_type}"
            )

            print(f"{column_name} added successfully!")

        else:
            print(f"{column_name} already exists!")

print("Database updated successfully!")