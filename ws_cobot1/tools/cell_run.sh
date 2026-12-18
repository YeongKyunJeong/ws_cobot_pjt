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
#   grip_weight.json  the lift weight calibration used (if present)
#   code/         local_changes.diff + untracked files: the code under test
#   driver_launch.log  the robot driver's log (T1), kernel_net.log  network events
#   report/       steps.csv, actions.csv, sheets.csv, alarms.csv, weight.csv, summary.md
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
START=$(date '+%F %T')
mkdir -p "$RUN"/{scans,marking,ros_log,report}
WEIGHT_CAL=${WEIGHT_CAL:-$HOME/.ros_cobot_real/grip_weight.json}
PKG_CAL=$REPO/ws_cobot1/install/seat_motion/share/seat_motion/config/grip_weight.json
{
    echo "start   $(date '+%F %T')"
    echo "mode    $MODE  ui=$UI  ROS_DOMAIN_ID=$ROS_DOMAIN_ID  ${EXTRA[*]}"
    echo "commit  $(git -C "$REPO" log -1 --format='%h %s')"
    echo "changes:"
    git -C "$REPO" status --short | sed 's/^/  /'
    # The motion server reads the local file, else the package's measured values.
    if [ -f "$WEIGHT_CAL" ]; then
        echo "weight calibration: local $WEIGHT_CAL (copied as grip_weight.json)"
        cp "$WEIGHT_CAL" "$RUN/grip_weight.json"
    elif [ -f "$PKG_CAL" ]; then
        echo "weight calibration: package $PKG_CAL (copied as grip_weight.json)"
        cp "$PKG_CAL" "$RUN/grip_weight.json"
    else
        echo "weight calibration: MISSING $WEIGHT_CAL (real Load / Unload will stop)"
    fi
    LINK_K=$HOME/.ros_cobot_real/marking_link.json
    if [ -f "$LINK_K" ]; then
        echo "marking thickness link at start: $(cat "$LINK_K")"
        cp "$LINK_K" "$RUN/marking_link_start.json"
    else
        echo "marking thickness link: none yet (1st marked sheet starts fixed, learns k)"
    fi
    echo "network:"
    ip -br addr 2>/dev/null | sed 's/^/  /'
    for host in 192.168.1.100 192.168.1.1; do      # robot controller, RG2
        ping -c 1 -W 1 "$host" >/dev/null 2>&1 && echo "  ping $host ok" || echo "  ping $host FAILED"
    done
    echo "robot driver: $(pgrep -af 'ros2 launch m0609_rg2_bringup' | head -1)"
} > "$RUN/meta.txt"
# The code under test, also when it is not committed: diff + untracked files.
mkdir -p "$RUN/code"
git -C "$REPO" diff HEAD > "$RUN/code/local_changes.diff"
git -C "$REPO" ls-files --others --exclude-standard -z \
    | (cd "$REPO" && xargs -0 -r cp --parents -t "$RUN/code" 2>/dev/null)
if [ "$MODE" = real ] && [ ! -f "$WEIGHT_CAL" ] && [ ! -f "$PKG_CAL" ]; then
    echo "WARNING: no lift weight calibration: the cell will not start (EX-13)."
    echo "         Calibrate first: ros2 run seat_motion calibrate_lift (see GRIP_WEIGHT.md)"
fi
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
    # Robot driver log (T1, started outside this script; 12-18 the network drop was
    # only in it) and the kernel's network / USB events of this run.
    DRV=$(pgrep -f 'ros2 launch m0609_rg2_bringup' | head -1)
    if [ -n "$DRV" ]; then
        DLOG=$(ls -d "${ROS_LOG_DIR_DRIVER:-$HOME/.ros/log}"/*-"$DRV" 2>/dev/null | tail -1)
        [ -n "$DLOG" ] && cp "$DLOG/launch.log" "$RUN/driver_launch.log" 2>/dev/null
    fi
    journalctl -k --since "$START" 2>/dev/null \
        | grep -iE 'eth|enx|r8152|usb|link|carrier' > "$RUN/kernel_net.log"
    python3 "$TOOLS/cell_report.py" "$RUN" || echo "report failed (records are kept)"
    echo "run folder: $RUN"
}
trap finish EXIT
trap 'exit 130' INT TERM HUP        # HUP: the terminal closed; still close the bag

echo "run folder: $RUN"
sleep 2
ROS_LOG_DIR="$RUN/ros_log" MARKING_LOG_DIR="$RUN/marking" SCAN_DIR="$RUN/scans" \
    ros2 launch seat_task cell.launch.py mode:="$MODE" ui:="$UI" scan_dir:="$RUN/scans" "${EXTRA[@]}" \
    2>&1 | tee -i "$RUN/cell.log"
