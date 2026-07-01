import sqlite3

DB_PATH = "notes.db"

connection = sqlite3.connect(DB_PATH)
connection.execute(
    "CREATE TABLE IF NOT EXISTS notes ("
    "user_id INTEGER NOT NULL, "
    "note_id INTEGER NOT NULL, "
    "text TEXT NOT NULL, "
    "PRIMARY KEY (user_id, note_id))"
)
connection.commit()


def get_notes(user_id: int) -> dict[int, str]:
    rows = connection.execute(
        "SELECT note_id, text FROM notes WHERE user_id = ? ORDER BY note_id", (user_id,)
    ).fetchall()
    return dict(rows)


def add_note(user_id: int, text: str) -> int:
    note_id = connection.execute(
        "SELECT COALESCE(MAX(note_id), 0) + 1 FROM notes WHERE user_id = ?", (user_id,)
    ).fetchone()[0]
    connection.execute(
        "INSERT INTO notes (user_id, note_id, text) VALUES (?, ?, ?)", (user_id, note_id, text)
    )
    connection.commit()
    return note_id


def edit_note(user_id: int, note_id: int, text: str) -> bool:
    cursor = connection.execute(
        "UPDATE notes SET text = ? WHERE user_id = ? AND note_id = ?", (text, user_id, note_id)
    )
    connection.commit()
    return cursor.rowcount > 0


def delete_note(user_id: int, note_id: int) -> bool:
    cursor = connection.execute(
        "DELETE FROM notes WHERE user_id = ? AND note_id = ?", (user_id, note_id)
    )
    connection.commit()
    return cursor.rowcount > 0
