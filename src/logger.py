import os
import csv
from datetime import datetime

class CSVLogger:
    """
    Class to log sensor data (e.g., IMU values, wheel speed) to a CSV file in real-time.
    """
    def __init__(self, output_dir="data/raw/run1", prefix="log"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Generate filename with date-time format: prefix_YYYYMMDD_HHMMSS.csv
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
                self.file.flush()  # Ensure data is written to disk immediately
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
