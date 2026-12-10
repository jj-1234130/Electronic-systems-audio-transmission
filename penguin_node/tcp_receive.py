import socket
import struct
from pathlib import Path

HOST = "0.0.0.0"
PORT = 5000

SAVE_DIR = Path("received_audio")
SAVE_DIR.mkdir(exist_ok=True)

# Choose "hex" (e.g. "52 49 46 46") or "dec" (e.g. "82 73 70 70")
BYTE_FORMAT = "hex"

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind((HOST, PORT))
    server.listen()

    print("Server listening on port", PORT)

    conn, address = server.accept()

    with conn:
        print("Connected by:", address)

        wav_file_path = SAVE_DIR / "audio_received.wav"
        txt_file_path = SAVE_DIR / "audio_bytes.txt"

        with open(wav_file_path, "wb") as wav_file, open(txt_file_path, "w", encoding="utf-8") as txt_file:
            while True:
                # Receive 4-byte packet length
                header = b""
                while len(header) < 4:
                    data = conn.recv(4 - len(header))
                    if not data:
                        break
                    header += data

                if not header:
                    break

                if len(header) != 4:
                    raise ConnectionError("Incomplete packet header")

                packet_length = struct.unpack("!I", header)[0]

                # Receive the complete audio packet
                packet = b""
                while len(packet) < packet_length:
                    data = conn.recv(packet_length - len(packet))
                    if not data:
                        raise ConnectionError("Incomplete audio packet")
                    packet += data

                # 1. Save complete WAV bytes
                wav_file.write(packet)

                # 2. Save readable bytes to text file
                if BYTE_FORMAT == "dec":
                    formatted_bytes = " ".join(str(b) for b in packet)
                else:
                    formatted_bytes = " ".join(f"{b:02x}" for b in packet)

                txt_file.write(formatted_bytes + "\n")

        print("Audio transmission complete")
        print("Saved WAV to:", wav_file_path.resolve())
        print("Saved byte log to:", txt_file_path.resolve())