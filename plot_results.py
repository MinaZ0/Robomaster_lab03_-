import os
import pandas as pd
import matplotlib.pyplot as plt

def plot_lab1_data(csv_path="data/raw/lab1_sensor_data.csv", output_dir="analysis/plots"):
    """
    Plots sensor data from Lab 1 in separate plot panes against time_step (or elapsed time).
    """
    if not os.path.exists(csv_path):
        print(f"[Plotter] Error: CSV file not found at '{csv_path}'")
        return
        
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "lab1_sensor_plots.png")
    
    df = pd.read_csv(csv_path)
    if df.empty:
        print(f"[Plotter] Warning: CSV file '{csv_path}' is empty.")
        return
        
    x_axis = df['time_step'] if 'time_step' in df.columns else df['timestamp']
    
    fig, axes = plt.subplots(4, 1, figsize=(12, 14), sharex=True)
    fig.suptitle("Lab Assignment 1: 2x2 Square Path Sensor Telemetry", fontsize=16, fontweight='bold')
    
    # 1. Position Pane (X, Y, Z)
    axes[0].plot(x_axis, df['pos_x'], label='Pos X (m)', color='tab:blue', linewidth=2)
    axes[0].plot(x_axis, df['pos_y'], label='Pos Y (m)', color='tab:green', linewidth=2)
    axes[0].plot(x_axis, df['pos_z'], label='Pos Z (m)', color='tab:red', linestyle='--', linewidth=1.5)
    axes[0].set_ylabel("Position (m)")
    axes[0].set_title("Position (X, Y, Z)")
    axes[0].grid(True, linestyle='--', alpha=0.6)
    axes[0].legend(loc='upper right')
    
    # 2. Attitude Pane (Yaw, Pitch, Roll)
    axes[1].plot(x_axis, df['yaw'], label='Yaw (deg)', color='tab:purple', linewidth=2)
    axes[1].plot(x_axis, df['pitch'], label='Pitch (deg)', color='tab:orange', linewidth=1.5)
    axes[1].plot(x_axis, df['roll'], label='Roll (deg)', color='tab:brown', linewidth=1.5)
    axes[1].set_ylabel("Angle (deg)")
    axes[1].set_title("Attitude Angles (Yaw, Pitch, Roll)")
    axes[1].grid(True, linestyle='--', alpha=0.6)
    axes[1].legend(loc='upper right')
    
    # 3. IMU Acceleration Pane
    axes[2].plot(x_axis, df['acc_x'], label='Acc X', color='tab:blue', alpha=0.8)
    axes[2].plot(x_axis, df['acc_y'], label='Acc Y', color='tab:green', alpha=0.8)
    axes[2].plot(x_axis, df['acc_z'], label='Acc Z', color='tab:red', alpha=0.8)
    axes[2].set_ylabel("Acc (g)")
    axes[2].set_title("IMU Linear Acceleration")
    axes[2].grid(True, linestyle='--', alpha=0.6)
    axes[2].legend(loc='upper right')
    
    # 4. IMU Gyroscope Pane
    axes[3].plot(x_axis, df['gyro_x'], label='Gyro X', color='tab:blue', alpha=0.8)
    axes[3].plot(x_axis, df['gyro_y'], label='Gyro Y', color='tab:green', alpha=0.8)
    axes[3].plot(x_axis, df['gyro_z'], label='Gyro Z', color='tab:purple', alpha=0.8)
    axes[3].set_ylabel("Gyro (deg/s)")
    axes[3].set_xlabel("Time Elapsed (seconds)")
    axes[3].set_title("IMU Gyroscope Angular Velocity")
    axes[3].grid(True, linestyle='--', alpha=0.6)
    axes[3].legend(loc='upper right')
    
    plt.tight_layout(rect=[0, 0.03, 1, 0.96])
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"[Plotter] Saved Lab 1 sensor telemetry plot to: {output_path}")
    
    # 5. Additional 2D Trajectory Plot (X vs Y)
    trajectory_path = os.path.join(output_dir, "lab1_2d_trajectory.png")
    plt.figure(figsize=(7, 7))
    plt.plot(df['pos_x'], df['pos_y'], marker='o', markersize=3, color='tab:blue', label='Robot Path')
    plt.scatter([df['pos_x'].iloc[0]], [df['pos_y'].iloc[0]], color='red', s=100, zorder=5, label='Start')
    plt.scatter([df['pos_x'].iloc[-1]], [df['pos_y'].iloc[-1]], color='green', s=100, zorder=5, label='End')
    plt.title("Lab 1: Robot 2D Trajectory (2x2 Tile Square Path)", fontsize=13, fontweight='bold')
    plt.xlabel("Position X (m)")
    plt.ylabel("Position Y (m)")
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.axis('equal')
    plt.legend()
    plt.savefig(trajectory_path, dpi=300)
    plt.close()
    print(f"[Plotter] Saved Lab 1 2D trajectory plot to: {trajectory_path}")


def plot_lab2_data(csv_path="data/raw/lab2_latency.csv", output_dir="analysis/plots"):
    """
    Plots latency measurements from Lab 2 against iteration steps.
    """
    if not os.path.exists(csv_path):
        print(f"[Plotter] Error: CSV file not found at '{csv_path}'")
        return
        
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "lab2_latency_plot.png")
    
    df = pd.read_csv(csv_path)
    if df.empty:
        print(f"[Plotter] Warning: CSV file '{csv_path}' is empty.")
        return
        
    avg_latency = df['latency_ms'].mean()
    
    plt.figure(figsize=(10, 5))
    plt.plot(df['iteration'], df['latency_ms'], marker='o', linewidth=1.5, color='tab:red', label='Latency per Iteration')
    plt.axhline(avg_latency, color='navy', linestyle='--', linewidth=2, label=f'Avg Latency ({avg_latency:.2f} ms)')
    
    plt.title("Lab Assignment 2: Read & Write Command Latency Test", fontsize=14, fontweight='bold')
    plt.xlabel("Iteration Step")
    plt.ylabel("Latency (ms)")
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"[Plotter] Saved Lab 2 latency plot to: {output_path}")


if __name__ == "__main__":
    plot_lab1_data()
    plot_lab2_data()
