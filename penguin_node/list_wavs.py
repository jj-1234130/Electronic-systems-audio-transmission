from pathlib import Path

folder = Path("/mnt/audiomoth")

wav_files = list(folder.glob("*.WAV")) + list(folder.glob("*.wav"))

for file in wav_files:
        print(file.name, file.stat().st_size, "bytes")

