# library imports and initialisations

import soundcard as sc
import numpy as np
import serial
import struct
import time
import io
import wave
from scipy.signal import resample_poly

PORT = "COM3"
BAUD = 921600

TARGET_RATE = 24000
DURATION = 5


# -----------------------------
# Record laptop/system audio
# -----------------------------

speaker = sc.default_speaker()

mic = sc.get_microphone(
    speaker.name,
    include_loopback=True
)

record_rate = 48000

print("Recording system audio...")

with mic.recorder(
    samplerate=record_rate
) as recorder:

    audio = recorder.record(
        numframes=record_rate * DURATION
    )

print("Recording finished")

# Convert stereo → mono (Audiomoth recording is mono)

if audio.ndim > 1:
    audio = np.mean(audio, axis=1)

# Resample 48 kHz to 24 kHz (computer audio is normally 48KHz 16 bit)

audio = resample_poly(
    audio,
    TARGET_RATE,
    record_rate
)

# convert floats to singed 16 bit

audio = np.clip(audio, -1.0, 1.0)

audio_int16 = (
    audio * 32767
).astype(np.int16)

# Build WAV file before sending it

wav_buffer = io.BytesIO()

with wave.open(wav_buffer, "wb") as wf:

    wf.setnchannels(1)

    wf.setsampwidth(2)

    wf.setframerate(TARGET_RATE)

    wf.writeframes(
        audio_int16.tobytes()
    )


wav_data = wav_buffer.getvalue()

file_size = len(wav_data)

print("WAV size:", file_size, "bytes")

# Set up serial connection to esp32

ser = serial.Serial(
    PORT,
    BAUD,
    timeout=1
)

time.sleep(3)

input(
    "Connect phone to ESP32_NET, "
    "open 192.168.4.1, "
    "wait for WebSocket connected, "
    "then press ENTER..."
)

# Send WAV size

ser.write(
    struct.pack("<I", file_size)
)

time.sleep(0.1)

# Send WAV data as chunks of 256 bytes

CHUNK_SIZE = 256

for i in range(
    0,
    file_size,
    CHUNK_SIZE
):

    chunk = wav_data[
        i:i + CHUNK_SIZE
    ]

    ser.write(chunk)

    time.sleep(0.005)


print("Finished sending")

ser.close()
