"""Single hardware profile for Camote OS.

One block that describes what the device can do: device class, CPU feature
flags, memory, the active model's size and whether it fits, and the runtime
family inferno recommends for the device.

This module is pure. Camote probes the hardware (``/proc``, psutil,
vcgencmd) and injects the values; inferno never touches the host itself.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from .runtime_manager import (
    check_runtime_device_compatibility,
    classify_runtime_device,
)

# CPU features the profile reports. Missing input means "unavailable".
CPU_FEATURE_FLAGS: tuple[str, ...] = ("dotprod", "i8mm", "asimd")


def _recommended_family_for_device(device_class: str) -> str:
    """Runtime family inferno recommends by default for a device class.

    Pi 5 has dotprod/i8mm (Cortex-A76) so ik_llama is the default; Pi 4 is
    ARMv8.0-A and must use llama_cpp. Unknown hardware gets llama_cpp
    because it is the broadly compatible family.
    """
    if device_class.startswith("pi5-"):
        return "ik_llama"
    return "llama_cpp"


def _optional_bytes(value: int | None) -> int | None:
    if value is None:
        return None
    return max(0, int(value))


def build_hardware_profile(
    *,
    pi_model_name: str,
    total_memory_bytes: int,
    available_memory_bytes: int | None,
    model_size_bytes: int | None,
    cpu_features: Iterable[str] | None = None,
) -> dict[str, Any]:
    """Build the hardware profile from injected hardware inputs.

    All values come from the caller; nothing is probed here.
    """
    total_bytes = max(0, int(total_memory_bytes or 0))
    device_class = classify_runtime_device(
        pi_model_name=pi_model_name or "",
        total_memory_bytes=total_bytes,
    )

    features = {str(name).strip().lower() for name in (cpu_features or ())}
    cpu_flags = {flag: flag in features for flag in CPU_FEATURE_FLAGS}

    available_bytes = _optional_bytes(available_memory_bytes)
    size_bytes = _optional_bytes(model_size_bytes)

    fits_available: bool | None = None
    if size_bytes is not None and available_bytes is not None:
        fits_available = size_bytes <= available_bytes

    family = _recommended_family_for_device(device_class)
    compatibility = check_runtime_device_compatibility(device_class, family)

    return {
        "device_class": device_class,
        "cpu_features": cpu_flags,
        "memory": {
            "total_bytes": total_bytes,
            "available_bytes": available_bytes,
        },
        "model": {
            "size_bytes": size_bytes,
            "fits_available": fits_available,
        },
        "runtime_compatibility": {
            "family": family,
            "compatible": bool(compatibility["compatible"]),
            "reason": compatibility["reason"],
            "recommended_family": compatibility["recommended_family"],
        },
    }
