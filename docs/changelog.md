# Changelog

All notable changes to LAMP-Toolkit will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Heart rate feature with aggregates: mean, min, max, std, median, resting, hrv_rmssd
- Feature registry for automatic discovery and documentation
- Comprehensive test fixtures with known expected values
- MkDocs documentation site
- GitHub Actions CI/CD workflows
- Pre-commit hooks configuration
- CONTRIBUTING.md with detailed guidelines

### Changed

- Updated pyproject.toml with PyPI metadata
- Enhanced pytest configuration

## [0.1.0] - TBD

### Added

- Initial release
- Core data loading infrastructure (LAMP API, CSV, JSON, Parquet)
- Location features: hometime, entropy, trips, significant_locations, trip_distance, trip_duration
- Screen features: screen_duration, screen_unlocks, screen_wakes, inactive_duration
- Communication features: call_number, call_duration, call_degree, text_number, text_degree
- Health features: step_count, sleep_duration, battery_level
- Motion features: acc_jerk
- Device features: app_time, data_quality, nearby_device_count
- Activities features: survey_results, game_performance
- Resolution parameter support for windowed aggregation
- Type hints throughout
- NumPy-style docstrings

[Unreleased]: https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit/releases/tag/v0.1.0
