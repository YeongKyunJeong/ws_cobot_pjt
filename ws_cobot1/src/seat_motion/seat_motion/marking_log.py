"""
Experiment log for marking runs: one row per run and one row per stroke.

Files go to seat_motion/experiment/marking_result/ in the source tree:
- marking_log.xlsx with sheets "runs" and "strokes" (needs python3-openpyxl),
  or marking_runs.csv / marking_strokes.csv if openpyxl is missing (Excel
  opens them as they are);
- run_<id>.log: every message of that run, for troubleshooting.

Writing the log never stops the robot: a write error is printed and skipped.
"""

import csv
import datetime
import os

RUN_COLUMNS = ['run_id', '시작', '끝', '걸린 시간(s)', '기호 수', '성공', '건너뜀',
               '재시도 합계', '결과', '오류', '펜 잡은 너비(mm)', '속도(%)', '누르는 힘(N)',
               '그리는 속도(mm/s, 100%)',
               'Z 강성(N/m)', '반납 xy 어긋남(mm)', '반납 z 차이(mm)', '반납 최대 힘(N)',
               '반납 첫 멈춤 z 차이(mm)', '반납 나선 탐색', '반납 탐색 이동(mm)',
               '눌러 꽂기 후 z 차이(mm)', '반납 dx(mm)', '반납 dy(mm)',
               '메모']
STROKE_COLUMNS = ['run_id', '시각', '기호 번호', '기호', 'x(mm)', 'y(mm)', '크기(mm)',
                  '획 번호', '시도', '닿은 z(mm)', '펜 길이(mm)', '그리퍼 너비(mm)', '최대 힘(N)',
                  '걸린 시간(s)', '결과', '오류',
                  '그릴 때 평균 힘(N)', '그릴 때 최소 힘(N)', '그릴 때 최대 힘(N)',
                  '그릴 때 z 최저(mm)', '그릴 때 z 최고(mm)', '접촉 끊김(s)',
                  '프로브 접촉 z(mm)', '프로브 멈춘 z(mm)', '그린 z(mm)',
                  '시작 방식', '프로브 시작 z(mm)', '검사 접촉 z(mm)', '시트 두께(mm)']


def default_dir():
    """
    Return seat_motion/experiment/marking_result in the source tree.

    Order: $SEAT_MARKING_RESULT_DIR, then <ws>/src/seat_motion/... found from
    this file (works for both colcon install and --symlink-install), then
    ./experiment/marking_result.
    """
    env = os.environ.get('SEAT_MARKING_RESULT_DIR')
    if env:
        return env
    if os.environ.get('MARKING_LOG_DIR'):         # cell_run.sh: the run folder
        return os.environ['MARKING_LOG_DIR']
    here = os.path.realpath(__file__)
    parts = here.split(os.sep)
    for key in ('install', 'build', 'src'):
        if key in parts:
            ws = os.sep.join(parts[:parts.index(key)])
            cand = os.path.join(ws, 'src', 'seat_motion', 'experiment', 'marking_result')
            if os.path.isdir(os.path.dirname(cand)):
                return cand
    return os.path.join(os.getcwd(), 'experiment', 'marking_result')


def _now():
    return datetime.datetime.now()


class MarkingLog:
    """Collect one run's rows and messages, then write them at the end."""

    def __init__(self, directory=None, echo=print):
        self.dir = directory or default_dir()
        self.echo = echo
        self.run = None
        self.strokes = []
        self.lines = []

    # -------------------------------------------------------------- recording

    def start(self, settings, note=''):
        t = _now()
        self.run = {'run_id': t.strftime('%Y%m%d_%H%M%S'), '시작': t, 'note': note,
                    'settings': settings, 'retries': 0}
        self.strokes = []
        self.lines = []
        self.msg(f'run {self.run["run_id"]} 시작 {note}')

    def msg(self, text):
        line = f'{_now():%H:%M:%S.%f}'[:-3] + ' ' + text
        self.lines.append(line)
        if self.echo:
            self.echo(line)

    def retry(self, what, error):
        if self.run is not None:
            self.run['retries'] += 1
        self.msg(f'재시도: {what} ({error})')

    def stroke(self, mark_i, mark, stroke_i, attempt, touch_z, max_force, secs, result,
               error='', tip=None, width=None, draw=None):
        if self.run is None:
            return
        self.strokes.append([self.run['run_id'], _now(), mark_i + 1, _symbol(mark.symbol),
                             round(mark.x_mm, 2), round(mark.y_mm, 2), round(mark.size_mm, 1),
                             stroke_i + 1, attempt, _r(touch_z), _r(tip), _r(width),
                             _r(max_force), _r(secs), result, error]
                            + [_r((draw or {}).get(k)) for k in
                               ('f_mean', 'f_min', 'f_max', 'z_min', 'z_max', 'lost_s',
                                'probe_touch_z', 'probe_stop_z', 'draw_z')]
                            + [(draw or {}).get('probe_mode'),
                               _r((draw or {}).get('probe_start_z')),
                               _r((draw or {}).get('insp_contact_z')),
                               _r((draw or {}).get('thickness_mm'))])

    def finish(self, marks, result, error=''):
        if self.run is None:
            return
        r, s = self.run, self.run['settings']
        end = _now()
        drawn = [m for m in marks if m.drawn == 1]
        row = [r['run_id'], r['시작'], end, _r((end - r['시작']).total_seconds()),
               len(marks), len(drawn), len(marks) - len(drawn), r['retries'], result, error,
               _r(r.get('grip_width')), s.get('speed_pct'), s.get('draw_force_n'),
               s.get('draw_vel'),
               s.get('draw_z_stiffness')]
        ins = r.get('insert') or {}
        row += [_r(ins.get('xy')), _r(ins.get('dz')), _r(ins.get('f_max'))]
        sea = r.get('search') or {}
        row += [_r(sea.get('stop_dz')),
                None if not sea else ('안 함' if not sea.get('searched')
                                      else '찾음' if sea.get('found') else '못 찾음'),
                _r(sea.get('shift_mm')), _r(sea.get('press_dz')),
                _r(ins.get('dx')), _r(ins.get('dy')), r['note']]
        self.msg(f'run 끝: {result} {error}')
        try:
            os.makedirs(self.dir, exist_ok=True)
            self._write(row)
            with open(os.path.join(self.dir, f'run_{r["run_id"]}.log'), 'w',
                      encoding='utf-8') as f:
                f.write('\n'.join(self.lines) + '\n')
        except Exception as e:      # the log must never stop the robot
            if self.echo:
                self.echo(f'기록 저장 실패 (마킹은 계속): {e!r}')
        self.run = None

    # -------------------------------------------------------------- files

    def _write(self, run_row):
        try:
            import openpyxl
        except ImportError:
            openpyxl = None
        if openpyxl is None:
            self._csv('marking_runs.csv', RUN_COLUMNS, [run_row])
            self._csv('marking_strokes.csv', STROKE_COLUMNS, self.strokes)
            return
        path = os.path.join(self.dir, 'marking_log.xlsx')
        wb = openpyxl.load_workbook(path) if os.path.exists(path) else None
        if wb is not None:
            heads = [[c.value for c in next(wb[n].iter_rows(max_row=1))]
                     for n in ('runs', 'strokes')]
            if heads != [RUN_COLUMNS, STROKE_COLUMNS]:      # columns changed: keep the old file
                os.replace(path, _aside(path))
                wb = None
        if wb is None:
            wb = openpyxl.Workbook()
            wb.active.title = 'runs'
            wb['runs'].append(RUN_COLUMNS)
            wb.create_sheet('strokes').append(STROKE_COLUMNS)
        wb['runs'].append(run_row)
        for row in self.strokes:
            wb['strokes'].append(row)
        wb.save(path)

    def _csv(self, name, columns, rows):
        path = os.path.join(self.dir, name)
        if os.path.exists(path):
            with open(path, encoding='utf-8-sig') as f:
                if next(csv.reader(f), None) != columns:    # columns changed: keep the old file
                    os.replace(path, _aside(path))
        new = not os.path.exists(path)
        # BOM only at the start of a new file, so Excel reads the Korean header
        with open(path, 'a', newline='', encoding='utf-8-sig' if new else 'utf-8') as f:
            w = csv.writer(f)
            if new:
                w.writerow(columns)
            for row in rows:
                w.writerow([v.strftime('%Y-%m-%d %H:%M:%S') if isinstance(v, datetime.datetime)
                            else v for v in row])


def _aside(path):
    """Name for an old log whose columns no longer match: name_old_YYYYmmdd_HHMMSS.ext."""
    root, ext = os.path.splitext(path)
    return f'{root}_old_{_now():%Y%m%d_%H%M%S}{ext}'


def _r(v):
    return None if v is None else round(float(v), 3)


def _symbol(s):
    return {0: 'X', 1: 'TRI', 2: 'O'}.get(s, str(s))
