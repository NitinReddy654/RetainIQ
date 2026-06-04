"""Tests for RetainIQ synthetic data generation."""

from pathlib import Path

from include.data_generation.generate_synthetic_data import generate_all


def test_generate_all_creates_files(tmp_path: Path):
    files = generate_all(tmp_path, seed=7, customer_count=25)
    assert len(files) == 4
    for path in files.values():
        assert path.exists()
        assert path.stat().st_size > 0
