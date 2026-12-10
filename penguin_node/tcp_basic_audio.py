
import socket
import struct

PI4_IP = "192.168.0.247"  # Replace with Pi 4 IP
PORT = 5000

PACKET_SIZE = 4096

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.connect((PI4_IP, PORT))

    with open("recordings/bird_sound.wav", "rb") as audio_file:
        while True:
            data = audio_file.read(PACKET_SIZE)

            if not data:
                break

            # Send packet length followed by audio bytes
            header = struct.pack("!I", len(data))

            client.sendall(header + data)

    print("Audio transmission complete")
