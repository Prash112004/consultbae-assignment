from pathlib import Path
import math

import av
import numpy as np


def extract_audio_metadata(file_path):
    """
    Extract audio metadata using PyAV.

    Returns:
        duration_seconds
        sample_rate_khz
        bitrate_kbps
        loudness_db
    """

    file_path = Path(file_path)

    with av.open(file_path) as container:

        # Find the first audio stream
        audio_stream = next(
            (
                stream
                for stream in container.streams
                if stream.type == "audio"
            ),
            None,
        )

        if audio_stream is None:
            raise ValueError(
                "No audio stream found in the uploaded file."
            )

        # -----------------------------------------
        # Duration
        # -----------------------------------------

        if audio_stream.duration is not None:
            duration_seconds = float(
                audio_stream.duration
                * audio_stream.time_base
            )

        elif container.duration is not None:
            duration_seconds = (
                float(container.duration) / 1_000_000
            )

        else:
            duration_seconds = 0.0

        # -----------------------------------------
        # Sample rate
        # -----------------------------------------

        sample_rate = (
            audio_stream.codec_context.sample_rate
        )

        sample_rate_khz = (
            sample_rate / 1000
            if sample_rate
            else 0.0
        )

        # -----------------------------------------
        # Bitrate
        # -----------------------------------------

        bitrate = (
            audio_stream.codec_context.bit_rate
        )

        if not bitrate:
            bitrate = audio_stream.bit_rate

        if bitrate:
            bitrate_kbps = bitrate / 1000

        elif duration_seconds > 0:
            # Fallback based on file size
            file_size_bits = file_path.stat().st_size * 8

            bitrate_kbps = (
                file_size_bits
                / duration_seconds
                / 1000
            )

        else:
            bitrate_kbps = 0.0

        # -----------------------------------------
        # Loudness
        # -----------------------------------------

        loudness_db = calculate_loudness(
            container,
            audio_stream,
        )

    return {
        "duration_seconds": round(
            duration_seconds,
            2,
        ),
        "sample_rate_khz": round(
            sample_rate_khz,
            2,
        ),
        "bitrate_kbps": round(
            bitrate_kbps,
            2,
        ),
        "loudness_db": round(
            loudness_db,
            2,
        ),
    }


def calculate_loudness(container, audio_stream):
    """
    Calculate approximate RMS loudness in dBFS.

    This is a simple loudness estimate rather than
    a broadcast-standard LUFS measurement.
    """

    squares = []
    total_samples = 0

    try:

        for frame in container.decode(audio_stream):

            array = frame.to_ndarray()

            if array.size == 0:
                continue

            # Convert integer PCM to floating point.
            if np.issubdtype(
                array.dtype,
                np.integer
            ):
                max_value = np.iinfo(
                    array.dtype
                ).max

                array = (
                    array.astype(np.float64)
                    / max_value
                )

            else:
                array = array.astype(
                    np.float64
                )

            squares.append(
                np.square(array)
            )

            total_samples += array.size

        if total_samples == 0:
            return -100.0

        mean_square = (
            np.concatenate(squares).mean()
        )

        rms = math.sqrt(mean_square)

        if rms <= 0:
            return -100.0

        return 20 * math.log10(rms)

    except Exception:
        return -100.0