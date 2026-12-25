"""Export the applied SQLite schema, without rows, for visual database tools.

Run from backend: python scripts/export_schema.py
Uses Python's standard library; opens the source database in read-only mode.
"""
import argparse
from pathlib import Path
import sqlite3


CORE_TABLES = {
    'accounts_user', 'catalog_category', 'catalog_product',
    'cart_cartitem', 'orders_order', 'orders_orderitem', 'orders_orderstatusevent',
    'orders_payment',
}


def quote(identifier):
    return '"' + identifier.replace('"', '""') + '"'


def dbml(connection, tables):
    lines = [
        '// Schema-only snapshot of the applied SQLite database. No records exported.',
        '// SQLite CHECK constraints and partial/expression indexes are in schema.sql.',
        '// Django on_delete behavior is application-level; references show DB relationships.',
        '',
    ]
    references = []
    for table in tables:
        lines.append(f'Table {quote(table)} {{')
        for _, name, kind, not_null, default, primary_key in connection.execute(f'PRAGMA table_info({quote(table)})'):
            options = []
            if primary_key:
                options.append('pk')
            if not_null or primary_key:
                options.append('not null')
            if default is not None:
                options.append('default: `' + default + '`')
            suffix = ' [' + ', '.join(options) + ']' if options else ''
            dbml_type = quote(kind) if ' ' in kind else (kind or 'blob')
            lines.append(f'  {quote(name)} {dbml_type}{suffix}')

        indexes = []
        for _, name, unique, origin, partial in connection.execute(f'PRAGMA index_list({quote(table)})'):
            if origin == 'pk':
                continue
            columns = [row[2] for row in connection.execute(f'PRAGMA index_info({quote(name)})')]
            if partial or any(column is None for column in columns):
                lines.append(f'  // Partial/expression index {name}: see schema.sql.')
                continue
            attributes = ['name: ' + "'" + name + "'"]
            if unique:
                attributes.append('unique')
            indexes.append('    (' + ', '.join(quote(column) for column in columns) + ') [' + ', '.join(attributes) + ']')
        if indexes:
            lines.extend(['', '  indexes {', *sorted(indexes), '  }'])
        lines.extend(['}', ''])
        for _, _, target_table, source_column, target_column, *_ in connection.execute(f'PRAGMA foreign_key_list({quote(table)})'):
            if target_table in tables:
                references.append(f'Ref: {quote(table)}.{quote(source_column)} > {quote(target_table)}.{quote(target_column)}')
    return '\n'.join([*lines, *sorted(references), ''])


def main():
    backend = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database', type=Path, default=backend / 'db.sqlite3')
    parser.add_argument('--output', type=Path, default=backend / 'docs/database')
    args = parser.parse_args()
    database = args.database.resolve()
    with sqlite3.connect(database.as_uri() + '?mode=ro', uri=True) as connection:
        objects = connection.execute(
            "SELECT type, name, sql FROM sqlite_master "
            "WHERE name NOT LIKE 'sqlite_%' AND sql IS NOT NULL "
            "ORDER BY CASE type WHEN 'table' THEN 0 WHEN 'index' THEN 1 ELSE 2 END, name"
        ).fetchall()
        tables = sorted(name for kind, name, _ in objects if kind == 'table')
        sql = '-- SQLite schema only; no INSERT statements or application data.\n\n'
        sql += '\n\n'.join(statement.rstrip(';') + ';' for _, _, statement in objects) + '\n'

        # Check that the exact DDL recreates all schema objects in an empty database.
        with sqlite3.connect(':memory:') as scratch:
            scratch.executescript(sql)
            for table in tables:
                for pragma in ['table_info', 'foreign_key_list']:
                    original = connection.execute(f'PRAGMA {pragma}({quote(table)})').fetchall()
                    recreated = scratch.execute(f'PRAGMA {pragma}({quote(table)})').fetchall()
                    if original != recreated:
                        raise RuntimeError(f'Schema verification failed: {table} {pragma}')
                if scratch.execute(f'SELECT COUNT(*) FROM {quote(table)}').fetchone()[0] != 0:
                    raise RuntimeError('Export unexpectedly contains rows.')
            recreated = scratch.execute(
                "SELECT type, name, sql FROM sqlite_master "
                "WHERE name NOT LIKE 'sqlite_%' AND sql IS NOT NULL "
                "ORDER BY CASE type WHEN 'table' THEN 0 WHEN 'index' THEN 1 ELSE 2 END, name"
            ).fetchall()
            if objects != recreated:
                raise RuntimeError('Schema object verification failed.')

        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / 'schema.sql').write_text(sql)
        core = sorted(CORE_TABLES.intersection(tables))
        (args.output / 'schema.dbml').write_text(dbml(connection, core))
        (args.output / 'schema-full.dbml').write_text(dbml(connection, tables))
        print(f'Exported {len(core)} store tables and {len(tables)} total tables to {args.output}.')
        print('SQL round-trip verified; all exported tables contain zero records.')


if __name__ == '__main__':
    main()
