"""Compile just SQLite table and unique-index declarations in an empty database."""

import re
import sqlite3
from collections import defaultdict
from contextlib import closing
from typing import NamedTuple

from collect import link

PREFIX = re.compile(r"(?:\s+|--[^\n]*(?:\n|$)|/\*.*?\*/|;)*", re.S)
# SQLite folds ASCII identifier case only, including quoted names.
FOLD = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")


def statements(text):
    # sqlite3 knows whether a semicolon closes a literal, trigger or statement.
    start = 0
    for mark in re.finditer(";", text + "\n;"):
        sql = text[start:mark.end()]
        if mark.start() >= len(text):
            sql += "\n;"
        if sqlite3.complete_statement(sql):
            offset = PREFIX.match(sql).end()
            if sql[offset:]:
                yield text.count("\n", 0, start + offset) + 1, sql[offset:]
            start = mark.end()
    if start < len(text):
        raise ValueError("Incomplete SQLite statement")


def declarations(db, text, corpus, filename):
    locations = {}

    def allow(action, first, second, database, _trigger):
        if action == sqlite3.SQLITE_CREATE_TABLE and not first.lower().startswith("sqlite_"):
            locations.setdefault(first.translate(FOLD), (first, line))
        if action in (sqlite3.SQLITE_INSERT, sqlite3.SQLITE_UPDATE) and first == "sqlite_master":
            return sqlite3.SQLITE_OK
        if action in (sqlite3.SQLITE_CREATE_TABLE, sqlite3.SQLITE_CREATE_INDEX,
                      sqlite3.SQLITE_READ, sqlite3.SQLITE_REINDEX):
            return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_FUNCTION and second.lower() != "load_extension":
            return sqlite3.SQLITE_OK
        # In particular, forbid SELECT (CREATE TABLE AS), ATTACH, PRAGMA and virtual tables.
        return sqlite3.SQLITE_DENY

    db.set_authorizer(allow)
    for line, statement in statements(text):
        if re.match(r"(?:PRAGMA\b|CREATE\s+INDEX\b)", statement, re.I):
            continue
        omitted = re.match(r"CREATE\s+(VIRTUAL\s+TABLE|VIEW|TRIGGER)\b", statement, re.I)
        if omitted:
            kind = " ".join(omitted[1].upper().split())
            note = corpus.say("Excluded {kind}", kind=corpus.say(kind))
            corpus.warnings.append(f"{filename}:{line} · {note}")
            continue
        if not re.match(r"CREATE\s+(?:TABLE|UNIQUE\s+INDEX)\b", statement, re.I):
            raise ValueError(f"Line {line}: supply a SQLite schema without data or migrations")
        try:
            db.execute(statement)
        except sqlite3.Error as exc:
            raise ValueError(f"SQLite declaration at line {line}: {exc}") from exc
    # Python 3.9–3.10 do not support None for removing a callback. Only our own
    # fixed metadata queries and bound identifiers run after this point.
    db.set_authorizer(lambda *_: sqlite3.SQLITE_OK)
    db.execute("PRAGMA foreign_key_check").fetchall()
    return locations.values()


class UniqueKey(NamedTuple):
    role: str
    names: tuple
    collations: tuple


def unique_keys(db, name, pk):
    keys = []
    has_pk_index = False
    for index in db.execute("SELECT * FROM pragma_index_list(?)", (name,)):
        if not index["unique"] or index["partial"]:
            continue
        has_pk_index |= index["origin"] == "pk"
        parts = list(db.execute('SELECT name, coll FROM pragma_index_xinfo(?) WHERE "key" ORDER BY seqno',
                                (index["name"],)))
        columns = tuple(c["name"] for c in parts)
        if None in columns:  # Expression indexes do not prove the column set unique.
            continue
        role = "PK" if index["origin"] == "pk" else "UNIQUE"
        keys.append(UniqueKey(role, columns, tuple(c["coll"].upper() for c in parts)))
    if pk and not has_pk_index:
        keys.append(UniqueKey("PK", tuple(pk), ("BINARY",)))  # INTEGER rowid alias
    return keys, has_pk_index


def child_bound(local, remote, unique, parent_unique, fields, parent_fields):
    """A child's key must distinguish rows under the parent's FK comparison."""
    candidates = [k for k in unique if set(k.names) <= set(local)]
    if not candidates:
        return "0..*"
    # FK matching applies the parent's conversion and collation. A binary UNIQUE
    # child can contain both 'a' and 'A' for one NOCASE parent. Require matching
    # declarations and comparison metadata instead of guessing across affinities.
    targets = [k for k in parent_unique if set(k.names) == set(remote) and len(k.names) == len(remote)]
    if not targets or len(set(local)) != len(local) or len(set(remote)) != len(remote):
        return "?"
    mapping = dict(zip(local, remote))

    def compatible(column, collation):
        other = mapping[column]
        declared = fields[column]["type"].upper()
        if declared == "ANY" or declared != parent_fields[other]["type"].upper():
            return False
        return all(k.collations[k.names.index(other)] == collation for k in targets)

    for key in candidates:
        if all(compatible(name, coll) for name, coll in zip(key.names, key.collations)):
            return "0..1"
    return "?"


def schema(corpus, sql_file=None):
    sql_file = sql_file or corpus.path
    filename = sql_file.relative_to(corpus.root).as_posix()
    graph = corpus.graph(
        corpus.say("SQLite relationships"),
        corpus.say("Child key → parent key. ON DELETE describes a change at the parent."), "erd")
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        locations = declarations(db, corpus.read(sql_file), corpus, filename)
        tables = {}
        for name, line in locations:
            source = f"{filename}:{line}"
            cols = list(db.execute("SELECT * FROM pragma_table_xinfo(?) ORDER BY cid", (name,)))
            pk = [c["name"] for c in sorted(cols, key=lambda c: c["pk"]) if c["pk"]]
            unique, indexed_pk = unique_keys(db, name, pk)
            fks = defaultdict(list)
            for row in db.execute("SELECT * FROM pragma_foreign_key_list(?) ORDER BY id, seq", (name,)):
                fks[row["id"]].append(row)
            local_keys = {row["from"].translate(FOLD) for rows in fks.values() for row in rows}
            fields = {}
            for col in cols:
                key = col["name"]
                # Only the INTEGER rowid alias is implicitly non-null in ordinary rowid tables.
                rowid = pk == [key] and not indexed_pk and col["type"].upper() == "INTEGER"
                flags = [flag for flag, present in (
                    ("PK", col["pk"]), ("FK", key.translate(FOLD) in local_keys),
                    ("UK", any(k.names == (key,) for k in unique) and pk != [key])
                ) if present]
                fields[key] = dict(name=key, type=col["type"] or "—", keys=flags,
                                   nullable=not (col["notnull"] or rowid))
            tables[name] = (pk, unique, fields, fks, source)
            compound = sorted((k.role, k.names) for k in unique if len(k.names) > 1)
            detail = " · ".join(f"{kind}({', '.join(key)})" for kind, key in compound)
            graph["nodes"].append(dict(id=name, label=name, kind="table", source=source,
                                       fields=list(fields.values()), **({"detail": detail} if detail else {})))
        names = {name.translate(FOLD): name for name in tables}
        for name, (pk, unique, fields, fks, source) in tables.items():
            for rows in fks.values():
                first = rows[0]
                parent = names.get(first["table"].translate(FOLD))
                if not parent:
                    raise ValueError(f"{source} · missing referenced table {first['table']}")
                parent_pk, parent_unique, parent_fields, _, _ = tables[parent]
                actual = {c.translate(FOLD): c for c in parent_fields}
                child = {c.translate(FOLD): c for c in fields}
                local = [child[r["from"].translate(FOLD)] for r in rows]
                remote = (parent_pk if first["to"] is None else
                          [actual[r["to"].translate(FOLD)] for r in rows])
                if len(local) != len(remote):
                    raise ValueError(f"{source} · missing or mismatched parent key")
                optional = any(fields[c]["nullable"] for c in local)
                children = child_bound(local, remote, unique, parent_unique, fields, parent_fields)
                if children == "?":
                    note = corpus.say("Child count unknown. Check type conversion and index collations.")
                    corpus.warnings.append(f"{source} · {name}({', '.join(local)}) → {parent} · {note}")
                fk = {"from": local, "to": remote, "parents": "0..1" if optional else "1",
                      "children": children, "identifying": set(local) <= set(pk),
                      "delete": first["on_delete"], "update": first["on_update"]}
                label = ", ".join(local) + " → " + ", ".join(remote)
                graph["edges"].append(link(name, parent, label, source, fk=fk))
    return graph
