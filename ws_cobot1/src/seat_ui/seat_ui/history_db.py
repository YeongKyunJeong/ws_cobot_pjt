"""SQLite 기록 (~/.seat_hmi/history.db, 환경 변수 SEAT_HMI_DIR로 위치 변경)."""

import json
import os
from pathlib import Path
import sqlite3
import time

from .constants import STIFFNESS


SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY, started REAL, ended REAL, user TEXT, sheets INTEGER);
CREATE TABLE IF NOT EXISTS sheets (
    run_id INTEGER, item_id INTEGER, slot INTEGER, started REAL, finished REAL,
    grade INTEGER, defect_type INTEGER, defect_x_mm REAL, defect_y_mm REAL, defect_d_mm REAL,
    defect_depth_mm REAL, defect_side INTEGER, marks TEXT, stiffness_map TEXT,
    thickness_map TEXT, step_times TEXT, cycle_time_s REAL, note TEXT,
    PRIMARY KEY (run_id, item_id));
CREATE TABLE IF NOT EXISTS points (
    id INTEGER PRIMARY KEY, run_id INTEGER, item_id INTEGER, stamp REAL, kind INTEGER,
    point_idx INTEGER, x_mm REAL, y_mm REAL, contact_z_mm REAL, depth_mm REAL, force_n REAL,
    ok INTEGER, discarded INTEGER DEFAULT 0, stiffness_pct REAL, zone INTEGER);
CREATE TABLE IF NOT EXISTS alarms (
    id INTEGER PRIMARY KEY, run_id INTEGER, stamp REAL, item_id INTEGER, level INTEGER,
    code TEXT, message TEXT);
CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY, run_id INTEGER, stamp REAL, level INTEGER, category TEXT, text TEXT);
CREATE TABLE IF NOT EXISTS heatmaps (
    run_id INTEGER, item_id INTEGER, kind INTEGER, path TEXT);
"""


class HistoryDB:
    """
    작업 시작 1회 = runs 한 줄. 그 안에 시트, 점 측정, 판정, 알람, 로그를 저장합니다.

    저장에 실패해도 HMI는 멈추지 않습니다. 실패하면 on_error로 한 번 알립니다.
    """

    def __init__(self, folder=None):
        self.folder = Path(folder or os.environ.get('SEAT_HMI_DIR') or Path.home() / '.seat_hmi')
        self.run_id = None
        self.on_error = None
        self.failed = False
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            (self.folder / 'heatmaps').mkdir(exist_ok=True)
            self.con = sqlite3.connect(str(self.folder / 'history.db'))
            # 점 · 로그마다 저장하므로 디스크 동기화를 줄입니다 (화면 스레드가 저장을 기다리지 않게).
            # WAL + NORMAL은 전원이 갑자기 꺼지면 마지막 몇 줄만 잃을 수 있고 파일은 깨지지 않습니다
            self.con.execute('PRAGMA journal_mode=WAL')
            self.con.execute('PRAGMA synchronous=NORMAL')
            self.con.executescript(SCHEMA)
            for table, column in (('sheets', 'step_times TEXT'), ('sheets', 'cycle_time_s REAL'),
                                  ('sheets', 'note TEXT'),
                                  ('points', 'stiffness_pct REAL'), ('points', 'zone INTEGER')):
                try:                                                    # 예전 DB 파일에 열 추가
                    self.con.execute(f'ALTER TABLE {table} ADD COLUMN {column}')
                except sqlite3.OperationalError:
                    pass
        except (OSError, sqlite3.Error) as e:
            self.con = None
            self._fail(e)

    def _fail(self, e):
        if not self.failed and self.on_error:
            self.on_error(f'기록 저장에 실패했습니다: {e}')
        self.failed = True

    def _run(self, sql, args=()):
        if self.con is None:
            return None
        try:
            cur = self.con.execute(sql, args)
            self.con.commit()
            return cur
        except sqlite3.Error as e:
            self._fail(e)
            return None

    def start_run(self, user):
        cur = self._run('INSERT INTO runs (started, user, sheets) VALUES (?, ?, 0)',
                        (time.time(), user))
        self.run_id = cur.lastrowid if cur else None

    def end_run(self, sheets):
        if self.run_id is not None:
            self._run('UPDATE runs SET ended=?, sheets=? WHERE id=?',
                      (time.time(), sheets, self.run_id))

    def sheet_started(self, item, slot):
        self._run('INSERT OR IGNORE INTO sheets (run_id, item_id, slot, started) '
                  'VALUES (?, ?, ?, ?)',
                  (self.run_id, item, slot, time.time()))

    def sheet_times(self, item, times, total):
        """단계 시간을 저장합니다. times = 11개(초, 건너뜀 -1)."""
        self._run('UPDATE sheets SET step_times=?, cycle_time_s=? '
                  'WHERE run_id IS ? AND item_id=?',
                  (json.dumps(times), total, self.run_id, item))

    def sheet_finished(self, item, grade):
        self._run('UPDATE sheets SET finished=?, grade=? WHERE run_id IS ? AND item_id=?',
                  (time.time(), grade, self.run_id, item))

    def result(self, r):
        self._run('UPDATE sheets SET grade=?, defect_type=?, defect_x_mm=?, defect_y_mm=?, '
                  'defect_d_mm=?, defect_depth_mm=?, defect_side=?, marks=?, stiffness_map=?, '
                  'thickness_map=?, note=? WHERE run_id IS ? AND item_id=?',
                  (r['grade'], r['defect_type'], r['defect_x_mm'], r['defect_y_mm'],
                   r['defect_d_mm'], r['defect_depth_mm'], r['defect_side'],
                   json.dumps(r['marks']), json.dumps(r['stiffness_map']),
                   json.dumps(r['thickness_map']), r.get('note', ''), self.run_id, r['item_id']))

    def point(self, m):
        pct = m.get('stiffness_pct', float('nan'))
        self._run('INSERT INTO points (run_id, item_id, stamp, kind, point_idx, x_mm, y_mm, '
                  'contact_z_mm, depth_mm, force_n, ok, stiffness_pct, zone) '
                  'VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
                  (self.run_id, m['item_id'], time.time(), m['kind'], m['point_idx'], m['x_mm'],
                   m['y_mm'], m['contact_z_mm'], m['depth_mm'], m['force_n'], int(m['ok']),
                   None if pct != pct else pct,    # NaN → NULL
                   m['zone']))

    def discard(self, item):
        """리셋으로 버린 측정값은 지우지 않고 discarded=1로 남깁니다."""
        self._run('UPDATE points SET discarded=1 WHERE run_id IS ? AND item_id=?',
                  (self.run_id, item))

    def heatmap(self, item, kind, image):
        if self.con is None:
            return
        what = 'stiffness' if kind == STIFFNESS else 'thickness'
        name = f'run{self.run_id or 0}_sheet{item}_{what}.png'
        path = self.folder / 'heatmaps' / name
        if image.save(str(path), 'PNG'):
            self._run('INSERT INTO heatmaps VALUES (?, ?, ?, ?)',
                      (self.run_id, item, kind, str(path)))

    def alarm(self, a):
        self._run('INSERT INTO alarms (run_id, stamp, item_id, level, code, message) '
                  'VALUES (?,?,?,?,?,?)',
                  (self.run_id, a['stamp'], a['item_id'], a['level'], a['code'], a['message']))

    def log(self, stamp, level, category, text):
        self._run('INSERT INTO logs (run_id, stamp, level, category, text) VALUES (?,?,?,?,?)',
                  (self.run_id, stamp, level, category, text))

    def close(self):
        if self.con is not None:
            self.con.close()
            self.con = None
