from pathlib import Path
import wave

from app.config import settings


def audio_dir() -> Path:
    if settings.database_url.startswith("sqlite:///"):
        root = Path(settings.database_url.replace("sqlite:///", "", 1)).parent
    else:
        root = Path("./data")
    path = root / "audio"
    path.mkdir(parents=True, exist_ok=True)
    return path


def pcm_path(meeting_id: int) -> Path:
    return audio_dir() / f"meeting_{meeting_id}.pcm"


def wav_path(meeting_id: int) -> Path:
    return audio_dir() / f"meeting_{meeting_id}.wav"


def append_pcm(meeting_id: int, chunk: bytes) -> None:
    with pcm_path(meeting_id).open("ab") as handle:
        handle.write(chunk)


def finalize_wav(meeting_id: int) -> str | None:
    source = pcm_path(meeting_id)
    if not source.exists() or source.stat().st_size == 0:
        return None
    target = wav_path(meeting_id)
    with source.open("rb") as raw, wave.open(str(target), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(16000)
        wav.writeframes(raw.read())
    return str(target)
