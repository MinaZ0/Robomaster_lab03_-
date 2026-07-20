# main.py


import sys
import os
import time
import threading

# Ensure workspace root is in sys.path
workspace_root = os.path.dirname(os.path.abspath(__file__))
if workspace_root not in sys.path:
    sys.path.insert(0, workspace_root)

from robomaster import robot

from src.config_loader import load_settings
from src.logger import CSVLogger

TILE_SIZE      = 0.5    # metres per tile
TILES_PER_SIDE = 2      # robot moves 2 tiles per side
MOVE_DIST      = TILE_SIZE  # advance one tile at a time

STOP_TIME      = 1.0    # seconds to hold position at each tile centre
MOVE_SPEED     = 0.5    # m/s forward speed
TURN_DEG       = -90    # degrees; negative = clockwise = right turn
TURN_SPEED     = 45     # deg/s rotation speed

SAMPLE_HZ      = 10     # sensor recording frequency (Hz)
SAMPLE_DT      = 1.0 / SAMPLE_HZ


CSV_HEADERS = [
    "step", "time_s", "phase",
    "acc_x", "acc_y", "acc_z",
    "gyro_x", "gyro_y", "gyro_z",
    "pos_x", "pos_y", "pos_z",
    "yaw", "pitch", "roll",
    "latency_ms",
]

_sensor_lock = threading.Lock()
_sensor = {
    "acc_x": 0.0,  "acc_y": 0.0,  "acc_z": 0.0,
    "gyro_x": 0.0, "gyro_y": 0.0, "gyro_z": 0.0,
    "pos_x": 0.0,  "pos_y": 0.0,  "pos_z": 0.0,
    "yaw":   0.0,  "pitch": 0.0,  "roll":  0.0,
}

_phase_lock   = threading.Lock()
_current_phase = "idle"


def set_phase(label):
    """Update the phase label that will be stamped on the next CSV rows."""
    global _current_phase
    with _phase_lock:
        _current_phase = label
    print(f"\n[Phase] ▶ {label}")


def _on_imu(imu_info):
    with _sensor_lock:
        _sensor["acc_x"]  = imu_info[0]
        _sensor["acc_y"]  = imu_info[1]
        _sensor["acc_z"]  = imu_info[2]
        _sensor["gyro_x"] = imu_info[3]
        _sensor["gyro_y"] = imu_info[4]
        _sensor["gyro_z"] = imu_info[5]


def _on_position(pos_info):
    with _sensor_lock:
        _sensor["pos_x"] = pos_info[0]
        _sensor["pos_y"] = pos_info[1]
        _sensor["pos_z"] = pos_info[2]


def _on_attitude(att_info):
    with _sensor_lock:
        _sensor["yaw"]   = att_info[0]
        _sensor["pitch"] = att_info[1]
        _sensor["roll"]  = att_info[2]


def _recording_loop(ep_robot, logger, start_time, stop_event):
    """
    Runs as a daemon thread.
    1. Measures round-trip connection latency (Lab 2) using ep_robot.get_version()
    2. Collects subscribed sensor information (Lab 1)
    3. Writes step rows to CSV and outputs log stream to the console
    """
    step = 0
    while not stop_event.is_set():
        
        t_lat_start = time.time()
        try:
            ep_robot.get_version()
            latency_ms = (time.time() - t_lat_start) * 1000.0
        except Exception:
            latency_ms = -1.0 
        
        t = time.time() - start_time

        with _phase_lock:
            phase = _current_phase
        with _sensor_lock:
            s = dict(_sensor)

        row = [
            step,
            round(t, 4),
            phase,
            round(s["acc_x"],  4), round(s["acc_y"],  4), round(s["acc_z"],  4),
            round(s["gyro_x"], 4), round(s["gyro_y"], 4), round(s["gyro_z"], 4),
            round(s["pos_x"],  4), round(s["pos_y"],  4), round(s["pos_z"],  4),
            round(s["yaw"],    4), round(s["pitch"],  4), round(s["roll"],   4),
            round(latency_ms,  2),
        ]

        logger.log_row(row)

        print(
            f"[{step:05d}] t={t:7.3f}s | phase={phase:<26s} | "
            f"pos=({s['pos_x']:+.3f},{s['pos_y']:+.3f}) m | "
            f"yaw={s['yaw']:+.1f}° | "
            f"latency={latency_ms:6.1f} ms"
        )

        step += 1
        time.sleep(SAMPLE_DT)
def main():
    config = load_settings()
    speed  = config["robot_params"]["chassis"]["default_speed_x"]
    logger = CSVLogger(output_dir="data/raw/run1", prefix="square_path")
    logger.start(CSV_HEADERS)
    print("[Main] Connecting to RoboMaster EP...")
    ep_robot = robot.Robot()
    stop_event = threading.Event()
    rec_thread = None

    try:
        ep_robot.initialize(conn_type="ap")
        print("[Main] Connected! SN:", ep_robot.get_sn())
        chassis = ep_robot.chassis

        # Subscribe to sensors at 10 Hz
        chassis.sub_imu(freq=SAMPLE_HZ, callback=_on_imu)
        chassis.sub_position(freq=SAMPLE_HZ, callback=_on_position)
        chassis.sub_attitude(freq=SAMPLE_HZ, callback=_on_attitude)
        time.sleep(0.5)  # Let first subscriptions settle

        # Start recording loop
        start_time = time.time()
        set_phase("init")
        rec_thread = threading.Thread(
            target=_recording_loop,
            args=(ep_robot, logger, start_time, stop_event),
            daemon=True,
        )
        rec_thread.start()

        # Execute 2x2 Square Path (always forward facing)
        side_names = ["north", "east", "south", "west"]

        print("\n[Main] ════════════════════════════════════════")
        print(f"[Main] Starting 2x2 Square Path + Latency Measurement")
        print(f"[Main] Side distance = {TILES_PER_SIDE * TILE_SIZE:.2f} m")
        print(f"[Main] Speed = {speed} m/s | Turn Speed = {TURN_SPEED} deg/s")
        print("[Main] ════════════════════════════════════════\n")

        for side_idx, side_name in enumerate(side_names):
            print(f"[Main] ── Side {side_idx + 1}/4 ({side_name.upper()}) ──────────────")

            # Move tile by tile (stop at each tile center)
            for tile_idx in range(TILES_PER_SIDE):
                label = f"s{side_idx+1}_{side_name}_t{tile_idx+1}"

                # Move forward 1 tile
                set_phase(label + "_move")
                print(f"[Main]   ➜ Moving {MOVE_DIST} m forward...")
                chassis.move(x=MOVE_DIST, y=0, z=0, xy_speed=speed).wait_for_completed()

                # Stop for 1 second
                set_phase(label + "_stop")
                print(f"[Main]   ■ Stopping for {STOP_TIME} s...")
                time.sleep(STOP_TIME)

            # Turn right 90 degrees to prepare for next side
            turn_label = f"s{side_idx+1}_{side_name}_turn_right"
            set_phase(turn_label)
            print(f"[Main]   ↻ Turning right 90°...")
            chassis.move(x=0, y=0, z=TURN_DEG, z_speed=TURN_SPEED).wait_for_completed()

        set_phase("complete")
        print("\n[Main] ✓ Square path completed successfully!")

    except KeyboardInterrupt:
        print("\n[Main] Program stopped by user.")
    except Exception as e:
        print(f"[Main] Error occurred: {e}")
    finally:
        # Stop background thread
        stop_event.set()
        if rec_thread is not None:
            rec_thread.join(timeout=2.0)

        # Unsubscribe
        try:
            ep_robot.chassis.unsub_imu()
            ep_robot.chassis.unsub_position()
            ep_robot.chassis.unsub_attitude()
        except Exception:
            pass

        logger.close()

        # Generate plots
        print("\n[Main] Generating plots...")
        try:
            from analysis.plot_logs import plot_sensor_data
            out = plot_sensor_data(logger.filepath)
            if out:
                print(f"[Main] Output plots saved to: {out}")
        except Exception as plot_err:
            print(f"[Main] Failed to generate plots: {plot_err}")

        # Disconnect from robot
        print("[Main] Releasing robot resources...")
        try:
            ep_robot.close()
        except Exception:
            pass
        print("[Main] Disconnected cleanly.")


if __name__ == "__main__":
    main()
