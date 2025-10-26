import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks

# -----------------------------
# Dataset
# -----------------------------
class RespDataset(Dataset):
    def __init__(self, csv_file, seq_length=1800):  # 30 sec window at 60 Hz
        self.data = pd.read_csv(csv_file)
        self.signal = self.data.iloc[:, 1].values  # assuming signal is in 2nd column
        self.seq_length = seq_length

    def __len__(self):
        return len(self.signal) - self.seq_length

    def __getitem__(self, idx):
        seq = self.signal[idx:idx + self.seq_length]
        seq = (seq - np.mean(seq)) / (np.std(seq) + 1e-6)  # normalize
        return torch.tensor(seq, dtype=torch.float32)

# -----------------------------
# Models
# -----------------------------
class Generator(nn.Module):
    def __init__(self, latent_dim=100, seq_length=1800):
        super(Generator, self).__init__()
        self.model = nn.Sequential(
            nn.Linear(latent_dim, 512),
            nn.ReLU(),
            nn.Linear(512, seq_length),
            nn.Tanh()
        )

    def forward(self, z):
        return self.model(z)


class Discriminator(nn.Module):
    def __init__(self, seq_length=1800):
        super(Discriminator, self).__init__()
        self.model = nn.Sequential(
            nn.Linear(seq_length, 512),
            nn.LeakyReLU(0.2),
            nn.Linear(512, 1),
            nn.Sigmoid()
        )

    def forward(self, x):
        return self.model(x)

# -----------------------------
# Respiration Rate Calculation
# -----------------------------
def compute_respiration_rate(signal, fs=60, plot_debug=False, title="Signal with Peaks"):
    """
    Estimate respiration rate from signal using peak detection.
    fs = 60 Hz (BIDMC dataset).
    """
    # normalize
    signal = (signal - np.mean(signal)) / (np.std(signal) + 1e-6)

    # allow peaks closer together (~0.3 sec = 18 samples apart)
    min_distance = int(fs * 0.3)

    # detect peaks with low threshold
    peaks, _ = find_peaks(signal, distance=min_distance, prominence=0.05)

    if plot_debug:
        plt.figure(figsize=(10, 4))
        plt.plot(signal, label="Signal")
        plt.plot(peaks, signal[peaks], "rx", label="Detected Peaks")
        plt.title(title)
        plt.legend()
        plt.show()

    if len(peaks) < 2:
        return 0

    duration_sec = len(signal) / fs
    breaths = len(peaks)
    rate_bpm = (breaths / duration_sec) * 60  # breaths per minute
    return int(rate_bpm)

# -----------------------------
# Plot & Save signals
# -----------------------------
def plot_signals(real, fake, epoch, out_dir="outputs"):
    os.makedirs(out_dir, exist_ok=True)
    plt.figure(figsize=(10, 5))
    plt.plot(real[:500], label="Original Signal", color="red", linestyle="dashed")
    plt.plot(fake[:500], label="Synthetic Signal", color="blue")
    plt.title("Original vs. Synthetic Respiratory Signal")
    plt.xlabel("Time (samples)")
    plt.ylabel("Amplitude")
    plt.legend()
    save_path = os.path.join(out_dir, f"epoch_{epoch+1}.png")
    plt.savefig(save_path)
    plt.close()
    print(f"✅ Saved: {save_path}")

# -----------------------------
# Training
# -----------------------------
def train_gan(csv_file, seq_length=1800, latent_dim=100, batch_size=16, epochs=50, lr=0.0002, fs=60):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    dataset = RespDataset(csv_file, seq_length)
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

    generator = Generator(latent_dim, seq_length).to(device)
    discriminator = Discriminator(seq_length).to(device)

    criterion = nn.BCELoss()
    optimizer_G = optim.Adam(generator.parameters(), lr=lr)
    optimizer_D = optim.Adam(discriminator.parameters(), lr=lr)

    for epoch in range(epochs):
        for i, real_seqs in enumerate(dataloader):
            real_seqs = real_seqs.to(device)

            # -----------------
            # Train Discriminator
            # -----------------
            optimizer_D.zero_grad()
            real_labels = torch.ones(real_seqs.size(0), 1).to(device)
            fake_labels = torch.zeros(real_seqs.size(0), 1).to(device)

            outputs = discriminator(real_seqs)
            d_loss_real = criterion(outputs, real_labels)

            z = torch.randn(real_seqs.size(0), latent_dim).to(device)
            fake_seqs = generator(z)
            outputs = discriminator(fake_seqs.detach())
            d_loss_fake = criterion(outputs, fake_labels)

            d_loss = d_loss_real + d_loss_fake
            d_loss.backward()
            optimizer_D.step()

            # -----------------
            # Train Generator
            # -----------------
            optimizer_G.zero_grad()
            z = torch.randn(real_seqs.size(0), latent_dim).to(device)
            fake_seqs = generator(z)
            outputs = discriminator(fake_seqs)
            g_loss = criterion(outputs, real_labels)

            g_loss.backward()
            optimizer_G.step()

        print(f"Epoch [{epoch+1}/{epochs}] LossD: {d_loss.item():.4f} LossG: {g_loss.item():.4f}")

        # Save plots & compute rates
        if (epoch + 1) % 5 == 0 or (epoch + 1) == epochs:
            real_signal = real_seqs[0].detach().cpu().numpy()
            fake_signal = fake_seqs[0].detach().cpu().numpy()

            # Plot
            plot_signals(real_signal, fake_signal, epoch)

            # Respiration Rate
            real_rate = compute_respiration_rate(real_signal, fs=fs)
            fake_rate = compute_respiration_rate(fake_signal, fs=fs)

            # Errors
            rate_error = abs(real_rate - fake_rate) / (real_rate + 1e-6)
            mae = np.mean(np.abs(real_signal - fake_signal))

            print(f"Real Respiration Rate : {real_rate}")
            print(f"Synthetic Respiration Rate : {fake_rate}")
            print(f"Mean Absolute Error : {mae}")
            print(f"Respiration Rate Error : {rate_error}")

# -----------------------------
# Run Training
# -----------------------------
if __name__ == "__main__":
    train_gan(r"C:\Project_114\hwlloe\datasets\bidmc_csv\bidmc_01_Signals.csv", fs=60)
