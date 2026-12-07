"""Unit tests for inferno.hardware_profile — single injected-input profile."""

from __future__ import annotations

from inferno.hardware_profile import build_hardware_profile

GIB = 1024 * 1024 * 1024


def test_pi5_8gb_with_dotprod_and_i8mm():
    profile = build_hardware_profile(
        pi_model_name="Raspberry Pi 5 Model B Rev 1.0",
        total_memory_bytes=8 * GIB,
        available_memory_bytes=5 * GIB,
        model_size_bytes=3 * GIB,
        cpu_features={"asimd", "dotprod", "i8mm", "fphp"},
    )

    assert profile["device_class"] == "pi5-8gb"
    assert profile["cpu_features"] == {"dotprod": True, "i8mm": True, "asimd": True}
    assert profile["memory"] == {"total_bytes": 8 * GIB, "available_bytes": 5 * GIB}
    assert profile["model"] == {"size_bytes": 3 * GIB, "fits_available": True}
    assert profile["runtime_compatibility"]["family"] == "ik_llama"
    assert profile["runtime_compatibility"]["compatible"] is True


def test_pi4_8gb_without_dotprod_recommends_llama_cpp():
    profile = build_hardware_profile(
        pi_model_name="Raspberry Pi 4 Model B Rev 1.4",
        total_memory_bytes=8 * GIB,
        available_memory_bytes=6 * GIB,
        model_size_bytes=3 * GIB,
        cpu_features={"asimd", "fphp"},
    )

    assert profile["device_class"] == "pi4-8gb"
    assert profile["cpu_features"]["dotprod"] is False
    assert profile["cpu_features"]["i8mm"] is False
    assert profile["cpu_features"]["asimd"] is True
    assert profile["runtime_compatibility"]["family"] == "llama_cpp"
    assert profile["runtime_compatibility"]["compatible"] is True


def test_unknown_device_gets_llama_cpp():
    profile = build_hardware_profile(
        pi_model_name="",
        total_memory_bytes=8 * GIB,
        available_memory_bytes=4 * GIB,
        model_size_bytes=None,
        cpu_features=None,
    )

    assert profile["device_class"] == "unknown"
    assert profile["cpu_features"] == {"dotprod": False, "i8mm": False, "asimd": False}
    assert profile["runtime_compatibility"]["family"] == "llama_cpp"
    assert profile["model"] == {"size_bytes": None, "fits_available": None}


def test_missing_memory_and_model_size_are_none_not_errors():
    profile = build_hardware_profile(
        pi_model_name="Raspberry Pi 5 Model B Rev 1.0",
        total_memory_bytes=8 * GIB,
        available_memory_bytes=None,
        model_size_bytes=None,
        cpu_features={"asimd", "dotprod"},
    )

    assert profile["device_class"] == "pi5-8gb"
    assert profile["memory"]["available_bytes"] is None
    assert profile["model"]["size_bytes"] is None
    assert profile["model"]["fits_available"] is None


def test_model_larger_than_available_memory_does_not_fit():
    profile = build_hardware_profile(
        pi_model_name="Raspberry Pi 5 Model B Rev 1.0",
        total_memory_bytes=8 * GIB,
        available_memory_bytes=2 * GIB,
        model_size_bytes=3 * GIB,
        cpu_features={"asimd"},
    )

    assert profile["model"]["fits_available"] is False
