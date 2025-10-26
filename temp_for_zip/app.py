import os
import numpy as np
import matplotlib
# Set Matplotlib to use the Agg backend (no GUI required)
matplotlib.use('Agg')

import matplotlib.pyplot as plt
from flask import Flask, render_template
import random
import string
from scipy.signal import find_peaks, butter, filtfilt

from flask import Flask, render_template, jsonify
import random
# Initialize Flask app
app = Flask(__name__)

# Directory to save generated plots
PLOT_DIR = "static/plots"
os.makedirs(PLOT_DIR, exist_ok=True)

# Function to generate random string for unique filenames
def generate_unique_filename(extension="png"):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=10)) + "." + extension

# Function to calculate respiratory rate
def calculate_respiration_rate(signal, sampling_rate=30):
    # Apply low-pass filter (optional for noise reduction)
    signal = butter_lowpass_filter(signal, 0.4, sampling_rate)

    # Detect peaks with adjusted parameters
    peaks, _ = find_peaks(signal, height=np.max(signal)*0.4, distance=sampling_rate/2)

    # If no peaks are detected, return zero and signal issue
    if len(peaks) == 0:
        return 0, "No valid peaks detected"

    # Calculate the time difference between each peak in seconds
    peak_times = peaks / sampling_rate
    time_diffs = np.diff(peak_times)

    # Calculate the respiration rate in breaths per minute
    if len(time_diffs) == 0:
        return 0, "No valid peaks detected"
    else:
        respiration_rate = 60 / np.mean(time_diffs)
        return respiration_rate, None

# Low-pass filter function for noise reduction (optional)
def butter_lowpass_filter(data, cutoff, fs, order=5):
    nyq = 0.5 * fs  # Nyquist Frequency
    normal_cutoff = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    y = filtfilt(b, a, data)
    return y

# Function to generate and save plots
def generate_plots():
    # Example random data for plotting (replace this with your actual signal data)
    time_axis = np.linspace(0, 10, 200)
    
    # Create random "real" and "synthetic" signals for each request
    real_signal = np.sin(2 * np.pi * random.uniform(0.1, 0.5) * time_axis)  # Random frequency
    synthetic_signal = real_signal + 0.1 * np.random.randn(len(real_signal))  # Adding noise

    # Calculate respiratory rates
    real_resp_rate, real_resp_error = calculate_respiration_rate(real_signal)
    synthetic_resp_rate, synthetic_resp_error = calculate_respiration_rate(synthetic_signal)

    # Calculate Mean Absolute Error (MAE)
    mae = np.abs(np.mean(real_signal) - np.mean(synthetic_signal))

    # Calculate Respiration Rate Error
    if real_resp_rate != 0:
        resp_rate_error = np.abs(real_resp_rate - synthetic_resp_rate) / real_resp_rate * 100
    else:
        resp_rate_error = np.nan  # If the real respiration rate is 0, return NaN to avoid division by zero

    # Generate unique filenames for each plot
    comparison_filename = generate_unique_filename("png")
    synthetic_filename = generate_unique_filename("png")

    # Handle the case when no valid peaks are detected
    if real_resp_rate == 0 or synthetic_resp_rate == 0:
        comparison_filename = "no_signal.png"  # Save a blank plot or error plot
        synthetic_filename = "no_signal.png"

        # Generate a blank or error plot
        plt.figure(figsize=(10, 6))
        plt.plot(time_axis, np.zeros_like(time_axis), label="No Valid Signal", color="gray")
        plt.title("No Valid Respiratory Signal")
        plt.xlabel("Time (seconds)")
        plt.ylabel("Amplitude")
        plt.legend()
        comparison_plot_path = os.path.join(PLOT_DIR, comparison_filename)
        plt.savefig(comparison_plot_path)
        plt.close()

        # Return the plot paths and calculated results
        return {
            "comparison": comparison_filename,
            "synthetic": synthetic_filename,
            "real_resp_rate": 0,
            "synthetic_resp_rate": 0,
            "mae": mae,
            "resp_rate_error": resp_rate_error,
            "breathing_pattern": "Invalid signal detected"
        }

    # Comparison plot (Real vs Synthetic)
    plt.figure(figsize=(10, 6))
    plt.plot(time_axis, real_signal, label="Real Respiratory Signal", color="blue")
    plt.plot(time_axis, synthetic_signal, label="Synthetic Respiratory Signal", color="red", linestyle="--")
    plt.title("Comparison of Real and Synthetic Respiratory Signals")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Amplitude")
    plt.legend()
    
    # Save the comparison plot
    comparison_plot_path = os.path.join(PLOT_DIR, comparison_filename)
    plt.savefig(comparison_plot_path)
    plt.close()

    # Save synthetic signal plot
    plt.figure(figsize=(10, 6))
    plt.plot(time_axis, synthetic_signal, color="green")
    plt.title("Synthetic Respiratory Signal")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Amplitude")
    synthetic_plot_path = os.path.join(PLOT_DIR, synthetic_filename)
    plt.savefig(synthetic_plot_path)
    plt.close()

    # Breathing Pattern Classification
    if real_resp_rate < 12:
        breathing_pattern = "Slow"
    elif 12 <= real_resp_rate < 20:
        breathing_pattern = "Normal"
    elif 20 <= real_resp_rate < 30:
        breathing_pattern = "Fast"
    else:
        breathing_pattern = "Very Fast"

    # Return the plot paths and calculated results
    return {
        "comparison": comparison_filename, 
        "synthetic": synthetic_filename,
        "real_resp_rate": real_resp_rate,
        "synthetic_resp_rate": synthetic_resp_rate,
        "mae": mae,
        "resp_rate_error": resp_rate_error,
        "breathing_pattern": breathing_pattern
    }

# Flask route to display the comparison plot and results
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/respiration")
def respiration():
    results = generate_plots()
    return render_template("respiration.html", 
                           plots=f"plots/{results['comparison']}", 
                           synthetic_plot=f"plots/{results['synthetic']}",
                           real_resp_rate=results["real_resp_rate"],
                           synthetic_resp_rate=results["synthetic_resp_rate"],
                           mae=results["mae"],
                           resp_rate_error=results["resp_rate_error"],
                           breathing_pattern=results["breathing_pattern"])

@app.route("/educational")
def educational():
    return render_template("educational.html")

@app.route("/breathing_pattern")
def breathing_pattern():
    return render_template("breathing_pattern.html")

@app.route("/exercise")
def exercise():
    return render_template("exercise.html")

@app.route('/get-breathing-data')
def get_breathing_data():
    # Simulating real-time breathing data
    breathing_data = [random.randint(40, 100) for _ in range(100)]
    return jsonify(breathing_data)

@app.route("/learn")
def learn():
    return render_template("learn.html")

# Run the app
if __name__ == "__main__":
    app.run(debug=True)
