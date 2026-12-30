from app.asr.base import AsrResult


class DisabledSpeakerEngine:
    name = "disabled"

    async def annotate(self, result: AsrResult) -> AsrResult:
        return result
