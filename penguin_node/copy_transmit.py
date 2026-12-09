from pathlib import Path
from aiohttp import web
import shutil

# -----------------------------
# FOLDERS
# -----------------------------

# AudioMoth SD card
SOURCE_FOLDER = Path("/mnt/audiomoth")

# Pi SD card
DEST_FOLDER = Path.home() / "penguin_node" / "recordings"

DEST_FOLDER.mkdir(parents=True, exist_ok=True)

# -----------------------------
# COPY NEWEST WAV
# -----------------------------

wav_files = (
    list(SOURCE_FOLDER.glob("*.WAV"))
    + list(SOURCE_FOLDER.glob("*.wav"))
)

if not wav_files:
    print("No WAV files found on AudioMoth SD card.")
    raise SystemExit

newest = max(wav_files, key=lambda f: f.stat().st_mtime)

destination = DEST_FOLDER / newest.name

print("Newest AudioMoth recording:")
print(newest)

print("\nCopying to Pi SD card...")

shutil.copy2(newest, destination)

print("Copy complete.")
print("Saved as:")
print(destination)

print("File size:", destination.stat().st_size, "bytes")

# -----------------------------
# WEB SERVER
# -----------------------------

async def home(request):

    size_bytes = destination.stat().st_size

    page = f"""
    <!DOCTYPE html>
    <html>

    <body>

    <h2>AudioMoth Transfer Benchmark</h2>

    <p>File: {destination.name}</p>
    <p>Size: {size_bytes} bytes</p>

    <button onclick="runTest()">Send WAV</button>

    <p id="result"></p>

    <script>

    async function runTest() {{

        const result = document.getElementById("result");

        result.innerText = "Transferring...";

        const start = performance.now();

        const response = await fetch(
            "/audio?nocache=" + Date.now()
        );

        const data = await response.arrayBuffer();

        const end = performance.now();

        const seconds = (end - start) / 1000;

        const bytes = data.byteLength;

        const MBps =
            (bytes / 1_000_000) / seconds;

        const Mbps =
            (bytes * 8 / 1_000_000) / seconds;

        result.innerHTML =
            "Received: " + bytes + " bytes<br>" +
            "Time: " + seconds.toFixed(3) + " s<br>" +
            "Speed: " + MBps.toFixed(3) + " MB/s<br>" +
            "Speed: " + Mbps.toFixed(3) + " Mb/s";

    }}

    </script>

    </body>
    </html>
    """

    return web.Response(
        text=page,
        content_type="text/html"
    )


async def audio(request):

    return web.FileResponse(
        path=destination,
        headers={
            "Content-Type": "audio/wav",
            "Cache-Control": "no-store"
        }
    )


app = web.Application()

app.router.add_get("/", home)
app.router.add_get("/audio", audio)

print("\nStarting Wi-Fi transfer server...")
print("Open the Pi IP address on your phone with :8080")

web.run_app(
    app,
    host="0.0.0.0",
    port=8080
)
