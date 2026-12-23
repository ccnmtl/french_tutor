"""Exit at startup, naming them, if tables or columns are missing."""
import os
import sys

import psycopg

from french_tutor.db import conninfo

EXPECTED = {
    'app_user': 'id keycloak_sub role created_at last_login_at',
    'chapters': 'id module title description custom_prompt order_index '
                'created_by updated_by created_at updated_at deleted_at',
    'chapter_materials': 'id chapter_id position name mime size_bytes kind '
                         'text_content image_data created_by created_at',
    'practice_sessions': 'id user_id module chapter_id is_preview '
                         'realtime_model image_analysis started_at ended_at '
                         'end_reason',
    'session_turns': 'id session_id seq speaker text created_at',
    'corrections': 'id session_id turn_seq utterance has_errors corrected '
                   'error_stage errors raw model created_at',
    'evaluations': 'session_id report_markdown report_data model created_at',
    'ai_requests': 'id user_id session_id kind model input_tokens '
                   'output_tokens ok created_at',
    'export_sessions': 'session_id student_uuid module chapter_title '
                       'started_at ended_at end_reason error_count',
    'export_turns': 'session_id',
    'export_corrections': 'session_id',
    'export_evaluations': 'session_id',
}


def missing(found: set) -> list:
    """Expected 'table.column' names that are not in found."""
    return [
        f'{table}.{column}'
        for table, columns in EXPECTED.items()
        for column in columns.split()
        if (table, column) not in found
    ]


def existing_columns() -> set:
    with psycopg.connect(conninfo()) as conn:
        return set(conn.execute(
            'SELECT table_name, column_name FROM information_schema.columns '
            "WHERE table_schema = 'public'").fetchall())


def main() -> None:
    # CI runs the image without a database.
    if os.getenv('SKIP_SCHEMA_CHECK') == 'true':
        print('schema check skipped')
        return
    absent = missing(existing_columns())
    if absent:
        sys.exit('database schema is missing: ' + ', '.join(absent))
    print('schema check passed')


if __name__ == '__main__':
    main()
