"""Protocol v1.0. Internal schedules and allocation for synthetic or functional runs."""
from contextlib import closing
from dataclasses import dataclass
from random import Random
from secrets import randbits, randbelow
import sqlite3

METHOD = "p03-v1-python-random-shuffle-1"


@dataclass(frozen=True)
class Slot:
    arm: str
    schedule: int

    def __post_init__(self):
        if self.arm not in ("R", "E") or type(self.schedule) is not int or not 1 <= self.schedule <= 8:
            raise ValueError("Expected R/E and schedule 1..8")

    @property
    def main(self):
        return tuple(f"M{(self.schedule - 1 + j) % 8 + 1}" for j in range(8))

    @property
    def errors(self):
        return self.schedule, (self.schedule + 2) % 8 + 1

    @property
    def transfer(self):
        return ("T1", "T2") if self.schedule in (1, 3, 6, 8) else ("T2", "T1")


SLOTS = tuple(Slot(arm, n) for arm in ("R", "E") for n in range(1, 9))


def shuffle(seed):
    if type(seed) is not int or seed < 0:
        raise ValueError("Use a nonnegative integer seed")
    slots = list(SLOTS)
    Random(seed).shuffle(slots)
    return tuple(slots)


def demo_draw(state):
    """Pass a private session mapping. Never consume a balanced slot."""
    if "p03_demo_v1" not in state:
        state["p03_demo_v1"] = randbelow(len(SLOTS))
    draw = state["p03_demo_v1"]
    if type(draw) is not int or not 0 <= draw < len(SLOTS):
        raise ValueError("Invalid demo draw")
    return SLOTS[draw]


@dataclass(frozen=True)
class Allocation:
    block: int
    position: int
    slot: Slot


class Ledger:
    """Single local experiment per SQLite file. Only opaque simulation IDs."""
    def __init__(self, path):
        self.path = str(path)
        if self.path in ("", ":memory:"):
            raise ValueError("Persistent ledger path required")
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS blocks (
                    id INTEGER PRIMARY KEY, method TEXT NOT NULL, seed TEXT UNIQUE NOT NULL
                );
                CREATE TABLE IF NOT EXISTS slots (
                    block INTEGER NOT NULL, position INTEGER NOT NULL,
                    arm TEXT NOT NULL, schedule INTEGER NOT NULL, session TEXT UNIQUE,
                    PRIMARY KEY(block, position), UNIQUE(block, arm, schedule)
                );
            """)

    def freeze(self, seed=None):
        """Store all 16 slots before allocation. New blocks queue in creation order."""
        if seed is None:
            seed = randbits(128)
        slots = shuffle(seed)
        with closing(sqlite3.connect(self.path)) as db, db:
            block = db.execute("INSERT INTO blocks(method,seed) VALUES (?,?)",
                               (METHOD, str(seed))).lastrowid
            db.executemany("INSERT INTO slots VALUES (?,?,?,?,NULL)",
                           ((block, j, s.arm, s.schedule) for j, s in enumerate(slots, 1)))
            return block

    def manifest(self, block):
        """Replay stored order without rerunning a pseudo-random generator."""
        with closing(sqlite3.connect(self.path)) as db:
            return self._read(db, block)

    @staticmethod
    def _read(db, block):
        meta = db.execute("SELECT method,seed FROM blocks WHERE id=?", (block,)).fetchone()
        if not meta or meta[0] != METHOD:
            raise ValueError("Unknown block or version")
        rows = db.execute("SELECT position,arm,schedule FROM slots WHERE block=? ORDER BY position",
                          (block,)).fetchall()
        slots = tuple(Slot(a, n) for _, a, n in rows)
        if [r[0] for r in rows] != list(range(1, 17)) or set(slots) != set(SLOTS):
            raise ValueError("Invalid allocation manifest")
        return meta[0], int(meta[1]), slots

    def assign(self, session, *, practice_complete):
        if practice_complete is not True or not isinstance(session, str) or not session.strip():
            raise ValueError("Complete practice and provide a session ID")
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT block,position,arm,schedule FROM slots WHERE session=?",
                             (session,)).fetchone()
            if row is None:
                row = db.execute("""SELECT block,position,arm,schedule FROM slots
                                    WHERE session IS NULL ORDER BY block,position LIMIT 1""").fetchone()
                if row is None:
                    raise LookupError("Freeze another block before allocating")
                db.execute("UPDATE slots SET session=? WHERE block=? AND position=?",
                           (session, row[0], row[1]))
            block, position, arm, schedule = row
            _, _, order = self._read(db, block)
            return Allocation(block, position, order[position - 1])
