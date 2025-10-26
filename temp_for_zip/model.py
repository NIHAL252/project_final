import torch
import torch.nn as nn

class Generator(nn.Module):
    def __init__(self):
        super(Generator, self).__init__()

        # DCGAN-style Generator Architecture
        self.model = nn.Sequential(
            # Latent vector (100) -> 64 filters, kernel size 4, stride 1, padding 0
            nn.ConvTranspose2d(100, 64, kernel_size=4, stride=1, padding=0, bias=False),  # Latent vector -> 64 filters
            nn.BatchNorm2d(64),
            nn.ReLU(True),

            # 64 filters -> 128 filters
            nn.ConvTranspose2d(64, 128, kernel_size=4, stride=2, padding=1, bias=False),  # 64 -> 128
            nn.BatchNorm2d(128),
            nn.ReLU(True),

            # 128 filters -> 256 filters
            nn.ConvTranspose2d(128, 256, kernel_size=4, stride=2, padding=1, bias=False),  # 128 -> 256
            nn.BatchNorm2d(256),
            nn.ReLU(True),

            # 256 filters -> 512 filters
            nn.ConvTranspose2d(256, 512, kernel_size=4, stride=2, padding=1, bias=False),  # 256 -> 512
            nn.BatchNorm2d(512),
            nn.ReLU(True),

            # 512 filters -> 1 channel (final output)
            nn.ConvTranspose2d(512, 1, kernel_size=4, stride=2, padding=1, bias=False),  # 512 -> 1 (output image)
            nn.Tanh()  # Output is 1 channel (28x28 grayscale image)
        )

    def forward(self, x):
        return self.model(x)

# Initialize the generator model
model = Generator()
if __name__ == "__main__":
    # Create a random latent vector (batch_size=1, channels=100, height=1, width=1)
    z = torch.randn(1, 100, 1, 1)

    # Generate an image
    fake_image = model(z)

    print("Generated image shape:", fake_image.shape)  # e.g., torch.Size([1, 1, 28, 28])

    # Save the generated image
    import torchvision.utils as vutils
    vutils.save_image(fake_image, "generated_sample.png", normalize=True)
    print("✅ Sample image saved as 'generated_sample.png'")

