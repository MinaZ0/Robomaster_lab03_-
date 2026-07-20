# analysis/plot_logs.py
"""
Lab 03 — Sensor Data & Latency Plotting Tool
===========================================
Reads the recorded CSV log file containing RoboMaster EP sensor data and latency measurements
and plots all channels against the time step (sample step index) in separate panes.
"""

import os
import glob
import pandas as pd
import matplotlib.pyplot as plt

def plot_sensor_data(csv_path=None):
    """
    Reads the CSV sensor log and generates a multi-pane plot showing:
    - Accelerometer (X, Y, Z)
    - Gyroscope (X, Y, Z)
    - Position (X, Y, Z)
    - Attitude (Yaw, Pitch, Roll)
    - Connection Latency (ms) - Spanning the entire width at the bottom
    
    All plotted against 'step' (the time step index).
    """
    if csv_path is None:
        # Find the latest CSV file in data/raw/run1/
        csv_files = glob.glob("data/raw/run1/square_path_*.csv")
        if not csv_files:
            print("[Plotter] Error: No log files found in data/raw/run1/")
            return None
        csv_path = max(csv_files, key=os.path.getctime)

    print(f"[Plotter] Reading log data from: {csv_path}")
    
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"[Plotter] Failed to read CSV file: {e}")
        return None

    # Verification of columns
    required_cols = ["step", "phase", "acc_x", "acc_y", "acc_z", "gyro_x", "gyro_y", "gyro_z", "pos_x", "pos_y", "pos_z", "yaw", "pitch", "roll", "latency_ms"]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        print(f"[Plotter] Warning: Missing columns in CSV: {missing_cols}")
    
    # ── Design layout using GridSpec or Subplot2Grid ──────────────────
    # 5 rows total: 
    # Rows 0-3: 3 columns each for X, Y, Z axes of IMU/Pos/Attitude
    # Row 4: 1 column spanning all 3 columns for latency RTT timeline
    fig = plt.figure(figsize=(15, 16))
    fig.suptitle(f"RoboMaster telemetry logs & Connection Latency\nSource: {os.path.basename(csv_path)}", fontsize=16, fontweight='bold')
    
    axes = {}
    
    # Rows 0 to 3
    plot_channels = [
        # (Row, Col, Column Name, Title, Y-Label, Color)
        # Row 0: Accelerometer
        (0, 0, "acc_x", "Accelerometer X", "Acc (m/s²)", "#e74c3c"),
        (0, 1, "acc_y", "Accelerometer Y", "Acc (m/s²)", "#e67e22"),
        (0, 2, "acc_z", "Accelerometer Z", "Acc (m/s²)", "#f1c40f"),
        
        # Row 1: Gyroscope
        (1, 0, "gyro_x", "Gyroscope X", "Gyro (rad/s)", "#2ecc71"),
        (1, 1, "gyro_y", "Gyroscope Y", "Gyro (rad/s)", "#27ae60"),
        (1, 2, "gyro_z", "Gyroscope Z", "Gyro (rad/s)", "#16a085"),
        
        # Row 2: Position
        (2, 0, "pos_x", "Position X (Forward)", "Position (m)", "#3498db"),
        (2, 1, "pos_y", "Position Y (Sideways)", "Position (m)", "#2980b9"),
        (2, 2, "pos_z", "Position Z (Vertical)", "Position (m)", "#8e44ad"),
        
        # Row 3: Attitude
        (3, 0, "yaw", "Attitude Yaw", "Angle (deg)", "#9b59b6"),
        (3, 1, "pitch", "Attitude Pitch", "Angle (deg)", "#34495e"),
        (3, 2, "roll", "Attitude Roll", "Angle (deg)", "#7f8c8d"),
    ]

    # Find phase transitions to draw vertical lines
    transitions = []
    if "phase" in df.columns and "step" in df.columns:
        last_phase = None
        for idx, row in df.iterrows():
            curr_phase = row["phase"]
            if curr_phase != last_phase:
                transitions.append((row["step"], curr_phase))
                last_phase = curr_phase

    # Create subplots for 12 sensor channels
    for r, c, col_name, title, ylabel, color in plot_channels:
        ax = plt.subplot2grid((5, 3), (r, c))
        axes[col_name] = ax
        
        if col_name in df.columns:
            ax.plot(df["step"], df[col_name], color=color, linewidth=1.5)
            ax.set_title(title, fontsize=10, fontweight='bold')
            ax.set_ylabel(ylabel, fontsize=9)
            ax.grid(True, linestyle="--", alpha=0.5)
            
            # Draw phase boundaries
            for step_val, phase_name in transitions:
                ax.axvline(x=step_val, color="gray", linestyle=":", alpha=0.4)
                if r == 0 and c == 0:
                    short_phase = phase_name.replace("square_path_", "")
                    ax.text(step_val, ax.get_ylim()[1], f" {short_phase}", rotation=90, 
                            verticalalignment='top', fontsize=7, color='gray', alpha=0.8)
        else:
            ax.text(0.5, 0.5, "Data N/A", ha='center', va='center', color='gray')
            ax.set_title(title, fontsize=10, fontweight='bold')

    # Create subplot for Latency spanning all 3 columns
    ax_lat = plt.subplot2grid((5, 3), (4, 0), colspan=3)
    axes["latency_ms"] = ax_lat
    
    if "latency_ms" in df.columns:
        avg_latency = df["latency_ms"].mean()
        ax_lat.plot(df["step"], df["latency_ms"], color="#e74c3c", linewidth=2.0, label="Latency (ms)")
        ax_lat.axhline(y=avg_latency, color="#c0392b", linestyle="--", linewidth=1.5, 
                       label=f"Avg Latency: {avg_latency:.2f} ms")
        ax_lat.set_title("Connection Latency RTT (Wi-Fi/USB Connection Delay)", fontsize=11, fontweight='bold')
        ax_lat.set_ylabel("Latency (ms)", fontsize=9)
        ax_lat.grid(True, linestyle="--", alpha=0.5)
        ax_lat.legend(loc="upper right", fontsize=9)
        
        # Draw phase boundaries on the latency plot
        for step_val, phase_name in transitions:
            ax_lat.axvline(x=step_val, color="gray", linestyle=":", alpha=0.4)
    else:
        ax_lat.text(0.5, 0.5, "Latency Data N/A", ha='center', va='center', color='gray')

    # Common x-label on bottom row
    ax_lat.set_xlabel("Time Step (sample index)", fontsize=10)

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    
    # Save the plot
    output_dir = "analysis/plots"
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate output file name based on CSV file name
    base_name = os.path.splitext(os.path.basename(csv_path))[0]
    output_path = os.path.join(output_dir, f"{base_name}_plots.png")
    
    plt.savefig(output_path, dpi=150)
    plt.close()
    
    print(f"[Plotter] Saved plot to: {output_path}")
    
    # Log average latency summary
    if "latency_ms" in df.columns:
        print(f"[Plotter] Average connection latency: {df['latency_ms'].mean():.2f} ms")
        
    return output_path

if __name__ == "__main__":
    plot_sensor_data()
