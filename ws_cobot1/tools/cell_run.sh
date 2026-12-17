#!/usr/bin/env bash
# One cell run with its records in one local folder (never in git).
#
#   ws_cobot1/tools/cell_run.sh real            # real robot, HMI
#   ws_cobot1/tools/cell_run.sh virtual --no-ui # emulator, no HMI
#
# Start the robot drivers first (sodreal / sodvir) in the same ROS_DOMAIN_ID.
# Ctrl+C ends the run; the bag is closed and report/ is written.
#
# $CELL_RUNS (default ~/ws_cobot_pjt/cell_runs)/<YYYYmmdd_HHMMSS>/
#   meta.txt      mode, domain, git commit and local changes
#   notes.md      fill in: sheets, real defects, what happened
#   bag/          /cell/*, /inspection/*, /motion/* (+ action goal status and
#                 feedback), /dsr01/joint_states, /onrobot_joint_states
#   cell.log      everything the nodes printed
#   ros_log/      per-node ROS log files
#   scans/        inspection scans (JSON, CSV, heatmap per sheet)
#   marking/      marking run logs and marking_log.xlsx
#   report/       steps.csv, actions.csv, sheets.csv, alarms.csv, summary.md
set -u
MODE=${1:-real}
UI=true
EXTRA=()                    # name:=value launch arguments, e.g. probe_speed:=4.0
for arg in "${@:2}"; do
    case "$arg" in
        --no-ui) UI=false ;;
        *:=*) EXTRA+=("$arg") ;;
        *) echo "usage: $0 real|virtual [--no-ui] [name:=value ...]"; exit 2 ;;
    esac
done
case "$MODE" in real|virtual) ;; *) echo "usage: $0 real|virtual [--no-ui] [name:=value ...]"; exit 2;; esac
if [ "${ROS_DOMAIN_ID:-}" = "77" ]; then
    echo "ROS_DOMAIN_ID=77 is another team's. export ROS_DOMAIN_ID=52"; exit 2
fi
export ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-52}
TOOLS=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$TOOLS/../.." && pwd)

RUN=${CELL_RUNS:-$HOME/ws_cobot_pjt/cell_runs}/$(date +%Y%m%d_%H%M%S)
mkdir -p "$RUN"/{scans,marking,ros_log,report}
{
    echo "start   $(date '+%F %T')"
    echo "mode    $MODE  ui=$UI  ROS_DOMAIN_ID=$ROS_DOMAIN_ID  ${EXTRA[*]}"
    echo "commit  $(git -C "$REPO" log -1 --format='%h %s')"
    echo "changes:"
    git -C "$REPO" status --short | sed 's/^/  /'
} > "$RUN/meta.txt"
cat > "$RUN/notes.md" <<'EOF'
# Run notes

| item | slot | real defect (where, size, depth) | expected grade | memo |
|---|---|---|---|---|
|  |  |  |  |  |

What happened / to improve:
-
EOF

ros2 bag record -o "$RUN/bag" --include-hidden-topics \
    -e '^/(cell|inspection|motion)/.*|^/dsr01/joint_states$|^/onrobot_joint_states$|^/rt_topic/seat_probe$' \
    > "$RUN/bag_record.log" 2>&1 &
BAG=$!

finish() {
    trap - EXIT INT TERM
    kill -TERM "$BAG" 2>/dev/null   # a background job ignores Ctrl+C (SIGINT)
    wait "$BAG" 2>/dev/null
    echo "end     $(date '+%F %T')" >> "$RUN/meta.txt"
    python3 "$TOOLS/cell_report.py" "$RUN" || echo "report failed (records are kept)"
    echo "run folder: $RUN"
}
trap finish EXIT
trap 'exit 130' INT TERM

echo "run folder: $RUN"
sleep 2
ROS_LOG_DIR="$RUN/ros_log" MARKING_LOG_DIR="$RUN/marking" \
    ros2 launch seat_task cell.launch.py mode:="$MODE" ui:="$UI" scan_dir:="$RUN/scans" "${EXTRA[@]}" \
    2>&1 | tee -i "$RUN/cell.log"
