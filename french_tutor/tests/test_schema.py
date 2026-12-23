import os
import unittest
from unittest import mock

from french_tutor import db, migrate, schema


def all_columns():
    return {
        (table, column)
        for table, columns in schema.EXPECTED.items()
        for column in columns.split()
    }


class SchemaTest(unittest.TestCase):

    def test_missing_names_the_column(self):
        found = all_columns() - {('chapters', 'title')}
        self.assertEqual(schema.missing(found), ['chapters.title'])

    def test_every_expected_table_is_created_by_a_migration(self):
        sql = ''.join(p.read_text() for p in migrate.pending_files(set()))
        for table in schema.EXPECTED:
            self.assertRegex(sql, rf'CREATE (TABLE|VIEW) {table}\b')

    def test_applied_migrations_are_not_pending(self):
        first = migrate.pending_files(set())[0].name
        names = [p.name for p in migrate.pending_files({first})]
        self.assertNotIn(first, names)

    @mock.patch.dict(os.environ, {}, clear=True)
    def test_conninfo_requires_settings(self):
        with self.assertRaisesRegex(RuntimeError, 'DATABASE_HOST'):
            db.conninfo()
