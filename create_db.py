import sqlite3


# Создаем базу данных и таблицу
def create_database():
    conn = sqlite3.connect('school_data.db')
    cursor = conn.cursor()

    # Создаем таблицу students
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER NOT NULL,
        grade TEXT NOT NULL
    )
    ''')

    conn.commit()
    conn.close()
    print("База данных и таблица успешно созданы!")


if __name__ == "__main__":
    create_database()