# This code is for sending audio to the server

import socket
import struct
import hashlib
from pathlib import Path

# Raspberry Pi 4B IPv4 address
PI4_IP = "192.168.1.100"  # Change this
PORT = 5000

# AudioMoth SD card mount point
SD_CARD = Path("/mnt/audiomoth")

CHUNK_SIZE = 4096


def calculate_hash(file_path):
    """Calculate SHA-256 checksum of the original WAV file."""

    hasher = hashlib.sha256()

    with open(file_path, "rb") as audio_file:
        while True:
            data = audio_file.read(CHUNK_SIZE)

            if not data:
                break

            hasher.update(data)

    return hasher.digest()


def send_recording(file_path):

    filename = file_path.name.encode("utf-8")
    file_size = file_path.stat().st_size

    if not 1 <= len(filename) <= 255:
        raise ValueError("Invalid filename length")

    checksum = calculate_hash(file_path)

    print(f"Sending {file_path.name}")
    print(f"File size: {file_size} bytes")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:

        client.settimeout(300)

        # Connect to Pi 4B
        client.connect((PI4_IP, PORT))

        # Send filename length (2 bytes)
        client.sendall(struct.pack("!H", len(filename)))

        # Send filename
        client.sendall(filename)

        # Send file size (8 bytes)
        client.sendall(struct.pack("!Q", file_size))

        # Send SHA-256 checksum (32 bytes)
        client.sendall(checksum)

        # Send WAV file in byte chunks
        with open(file_path, "rb") as audio_file:

            while True:

                data = audio_file.read(CHUNK_SIZE)

                if not data:
                    break

                client.sendall(data)

        # Wait for receiver acknowledgement
        response = b""

        while len(response) < 2:
            chunk = client.recv(2 - len(response))

            if not chunk:
                raise ConnectionError("No acknowledgement received")

            response += chunk

        if response == b"OK":
            print(f"Successfully transferred {file_path.name}")
        else:
            raise RuntimeError("Receiver rejected recording")


def main():

    recordings = sorted(
        list(SD_CARD.glob("*.wav")) +
        list(SD_CARD.glob("*.WAV"))
    )

    if not recordings:
        print("No WAV files found")
        return

    print(f"Found {len(recordings)} recordings")

    for recording in recordings:

        try:
            send_recording(recording)

        except Exception as error:
            print(f"Transfer failed: {recording.name}: {error}")
            break


if __name__ == "__m"

