from pathlib import Path

from app.audio_utils import extract_audio_metadata


TEST_AUDIO = Path("audio/test.wav")


def test_audio_metadata():

    if not TEST_AUDIO.exists():
        return

    metadata = extract_audio_metadata(
        TEST_AUDIO
    )

    assert metadata["duration_seconds"] > 0
    assert metadata["sample_rate_khz"] > 0
    assert metadata["bitrate_kbps"] > 0
    assert metadata["loudness_db"] <= 0