"""Local storage for submitted practice answers."""

import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path


DATABASE = Path(__file__).resolve().parents[1] / 'data/interview/runtime/practice.sqlite3'


def save_submission(owner, question_id, question, answer, feedback):
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DATABASE)) as connection, connection:
        connection.execute('BEGIN IMMEDIATE')
        connection.execute('''
            CREATE TABLE IF NOT EXISTS practice_submissions (
                id INTEGER PRIMARY KEY,
                question_id TEXT NOT NULL,
                answer TEXT NOT NULL,
                feedback_json TEXT NOT NULL,
                submitted_at TEXT NOT NULL,
                owner TEXT,
                question TEXT
            )
        ''')
        columns = {column[1] for column in connection.execute('PRAGMA table_info(practice_submissions)')}
        if 'owner' not in columns:
            connection.execute('ALTER TABLE practice_submissions ADD COLUMN owner TEXT')
        if 'question' not in columns:
            connection.execute('ALTER TABLE practice_submissions ADD COLUMN question TEXT')
        connection.execute('''
            INSERT INTO practice_submissions (owner, question_id, question, answer, feedback_json, submitted_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            owner,
            question_id,
            question,
            answer,
            json.dumps(feedback, ensure_ascii=False),
            datetime.now(timezone.utc).isoformat(),
        ))


def practice_history(owner, submission_id=None):
    if owner is None or not DATABASE.is_file():
        return []
    with closing(sqlite3.connect(DATABASE.resolve().as_uri() + '?mode=ro', uri=True)) as connection:
        connection.row_factory = sqlite3.Row
        columns = {column[1] for column in connection.execute('PRAGMA table_info(practice_submissions)')}
        if 'owner' not in columns:
            return []
        if submission_id is None:
            return [dict(row) for row in connection.execute('''
                SELECT id, question_id, question, submitted_at
                FROM practice_submissions WHERE owner = ? ORDER BY id DESC
            ''', (owner,))]
        rows = connection.execute('''
            SELECT id, question_id, question, answer, feedback_json, submitted_at
            FROM practice_submissions WHERE owner = ? AND id = ?
        ''', (owner, submission_id))
        records = []
        for row in rows:
            record = dict(row)
            record['feedback'] = json.loads(record.pop('feedback_json'))
            records.append(record)
        return records
