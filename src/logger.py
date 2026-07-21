import time
import pandas as pd
import os
import csv
from datetime import datetime

class CSVLogger:
    """
    Class to log sensor data (e.g., IMU values, wheel speed) to a CSV file in real-time.
    """
    def __init__(self, output_dir="data/raw", prefix="log", filepath=None):
        if filepath:
            self.filepath = filepath
            os.makedirs(os.path.dirname(os.path.abspath(self.filepath)), exist_ok=True)
        else:
            self.output_dir = output_dir
            os.makedirs(self.output_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.filepath = os.path.join(self.output_dir, f"{prefix}_{timestamp}.csv")
        self.file = None
        self.writer = None

    def start(self, headers):
        """Opens the CSV file and writes the header row."""
        try:
            self.file = open(self.filepath, mode='w', newline='', encoding='utf-8')
            self.writer = csv.writer(self.file)
            self.writer.writerow(headers)
            print(f"[Logger] Started logging to: {self.filepath}")
        except Exception as e:
            print(f"[Logger] Failed to start log file: {e}")

    def log_row(self, data):
        """Writes a row of data fields to the CSV file."""
        if self.writer:
            try:
                self.writer.writerow(data)
                self.file.flush()
            except Exception as e:
                print(f"[Logger] Error writing data row: {e}")

    def close(self):
        """Closes the active file stream."""
        if self.file:
            try:
                self.file.close()
                print(f"[Logger] Log file closed. Saved at: {self.filepath}")
            except Exception as e:
                print(f"[Logger] Error closing log file: {e}")
            finally:
                self.file = None
                self.writer = None


data_log = []

def record_data(iteration, latency, current_pos, current_att):
    data_log.append({
        "Iteration": iteration,
        "Timestamp": time.time(),
        "Latency_sec": latency,
        "Pos_X": current_pos["x"],
        "Pos_Y": current_pos["y"],
        "Pos_Z": current_pos["z"],
        "Yaw": current_att["yaw"],
        "Pitch": current_att["pitch"],
        "Roll": current_att["roll"]
    })
    print(f"Iter: {iteration} | Latency: {latency:.4f}s | Pos: {current_pos['x']:.2f}, {current_pos['y']:.2f}")

def save_log():
    os.makedirs("data/raw", exist_ok=True)
    df = pd.DataFrame(data_log)
    df.to_csv("data/raw/robomaster_lab_data.csv", index=False)
    print("\nSaved: data/raw/robomaster_lab_data.csv")