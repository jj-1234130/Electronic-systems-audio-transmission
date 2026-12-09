from pathlib import Path
from aiohttp import web
import time

AUDIO_FOLDER = Path("/mnt/audiomoth")

def get_newest_wav():
    files = list(AUDIO_FOLDER.glob("*.WAV")) + list(AUDIO_FOLDER.glob("*.wav"))

    if not files:
        return None

    return max(files, key=lambda f: f.stat().st_mtime)


async def home(request):
    wav = get_newest_wav()

    if wav is None:
        return web.Response(text="No WAV files found")

    size_bytes = wav.stat().st_size

    page = f"""
    <!DOCTYPE html>
    <html>
    <body>

    <h2>AudioMoth Wi-Fi Benchmark</h2>

    <p>File: {wav.name}</p>
    <p>Size: {size_bytes} bytes</p>

    <button onclick="runTest()">Start transfer benchmark</button>

    <p id="result"></p>

    <script>
    async function runTest() {{

        const result = document.getElementById("result");

        result.innerText = "Transferring...";

        const start = performance.now();

        const response = await fetch("/audio?nocache=" + Date.now());

        const data = await response.arrayBuffer();

        const end = performance.now();

        const seconds = (end - start) / 1000;

        const bytes = data.byteLength;

        const MBps = (bytes / 1_000_000) / seconds;

        const Mbps = (bytes * 8 / 1_000_000) / seconds;

        result.innerHTML =
            "Received: " + bytes + " bytes<br>" +
            "Time: " + seconds.toFixed(3) + " s<br>" +
            "Throughput: " + MBps.toFixed(3) + " MB/s<br>" +
            "Throughput: " + Mbps.toFixed(3) + " Mb/s";
    }}
    </script>

    </body>
    </html>
    """

    return web.Response(text=page, content_type="text/html")


async def audio(request):
    wav = get_newest_wav()

    if wav is None:
        return web.Response(text="No WAV files found", status=404)

    start = time.perf_counter()

    response = web.FileResponse(
        path=wav,
        headers={
            "Content-Type": "audio/wav",
            "Cache-Control": "no-store"
        }
    )

    elapsed = time.perf_counter() - start

    print(
        f"Started serving {wav.name} "
        f"({wav.stat().st_size} bytes)"
    )

    return response


app = web.Application()

app.router.add_get("/", home)
app.router.add_get("/audio", audio)

print("Starting benchmark server...")

web.run_app(
    app,
    host="0.0.0.0",
    port=8080
)
