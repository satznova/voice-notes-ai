import io     # in-memory file: lets us build a WAV without touching the disk
import os     # file name helper for the upload
import sys    # gives access to command-line arguments (sys.argv)
import wave   # standard library module to write .wav files

import httpx  # HTTP client used to call the FastAPI backend
import sounddevice as sd  # talks to the microphone (via PortAudio)

class AudioRecorder:
    """Records from the default microphone and returns WAV bytes."""

    def __init__(self, seconds: int = 5, rate: int = 16000):
        self.seconds = seconds  # how long to record
        # Sample rate = how many audio measurements are taken per second.
        # Pulse-code modulation (PCM): Converts continuous analog signal to digital numbers (1s and 0s) 
        # 16000 Hz (16 kHz) is enough for speech and keeps the file small.
        self.rate = rate

    def record(self) -> bytes:
        print(f"Recording {self.seconds}s...")

        # sd.rec() starts recording in the background and returns immediately.
        #   frames     = seconds * rate (total number of samples to capture)
        #   channels=1 = mono (one mic, enough for speech)
        #   dtype      = each sample is a 16-bit integer (the standard WAV format)
        # The result is a NumPy array that fills up as the recording runs.
        audio = sd.rec(
            int(self.seconds * self.rate), samplerate=self.rate, channels=1, dtype="int16"
        )

        # Block until the recording is finished, otherwise we'd read a half-empty array.
        sd.wait()
        print("Done.")

        # Raw samples are just numbers. A WAV file = a small header
        # (channels, sample size, rate) + the raw samples.
        # BytesIO acts like a file but lives in memory, so we can return the bytes directly
        # (e.g. to send them to the API) without saving anything.
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1)           # mono
            w.setsampwidth(2)           # 2 bytes per sample = 16-bit
            w.setframerate(self.rate)   # must match the rate we recorded at
            w.writeframes(audio.tobytes())  # NumPy array -> raw bytes -> WAV body
        return buf.getvalue()  # the complete WAV file as bytes

    def save(self, path: str) -> None:
        # Record, then write the WAV bytes to disk ("wb" = write binary).
        with open(path, "wb") as f:
            f.write(self.record())


# Entry point guard: this block only runs when you run this file directly
if __name__ == "__main__":
    # usage: python record.py [seconds] [out.wav]
    # sys.argv[0] is the script name, so extra arguments start at index 1.
    # Each one falls back to a default when it isn't provided.

    # Client (CLI/Streamlit) -> FastAPI -> LLM Call -> FastAPI -> Client(CLI/Streamlit)
    # STEP 1: Record and Store as .wav file
    seconds = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    out = sys.argv[2] if len(sys.argv) > 2 else "audio/note.wav"
    AudioRecorder(seconds).save(out)
    print(f"Saved {out}")

    # STEP 2: Call Fast-API
    # Send the saved .wav as a multipart upload; the field name "audio" must match the
    # `audio` parameter of POST /transcribe in fast_api.py.

    API_URL = "http://localhost:8000/transcribe"  # start the backend first (see README)

    with open(out, "rb") as f:
        resp = httpx.post(
            API_URL,
            files={"audio": (os.path.basename(out), f, "audio/wav")},
            timeout=60,  # Gemini can take a while on longer clips
        )
    if resp.status_code == 200:
        print(resp.json()["summary"])
    else:
        print(f"ERROR {resp.status_code}: {resp.json().get('detail', resp.text)}")


    API_URL = "http://localhost:8000/transcribe_formatted"  # start the backend first (see README)

    with open(out, "rb") as f:
        resp = httpx.post(
            API_URL,
            files={"audio": (os.path.basename(out), f, "audio/wav")},
            timeout=60,  # Gemini can take a while on longer clips
        )
    if resp.status_code == 200:
        print(resp.json())
    else:
        print(f"ERROR {resp.status_code}: {resp.json().get('detail', resp.text)}")
