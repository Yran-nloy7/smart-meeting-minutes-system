from app.config import settings
from app.speaker.disabled import DisabledSpeakerEngine


def create_speaker_engine():
    # 后续可在此接入 FunASR CAM++、ERes2Net、3D-Speaker。
    if settings.speaker_engine == "disabled":
        return DisabledSpeakerEngine()
    return DisabledSpeakerEngine()
