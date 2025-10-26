# Changelog

All notable changes to TimedVault will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-10-26

### Added
- Initial release of TimedVault
- Core file locking functionality with time-based access control
- External time verification using timeapi.io (primary) and worldtimeapi.org (backup)
- Offline unlock protection (requires internet connection)
- Fernet encryption (AES-128 CBC + HMAC) for secure file storage
- Weekly schedule configuration with three input methods:
  - Inline schedule strings (`-s "mon:09:00-17:00;tue:10:00-15:00"`)
  - JSON schedule files (`-S schedule.json`)
  - Set-week format (`--set-week "09:00-17:00"`)
- Multiple time ranges per day support
- Delay timer functionality (seconds/minutes/hours format)
- Countdown display with cancellation support (Ctrl+C)
- Command-line interface with short and long options
- File management features:
  - Lock files with custom titles and schedules
  - View/unlock files with time validation
  - List all locked files with metadata
  - Overwrite protection with `--overwrite` flag
- Executable building system:
  - Automatic random key generation at build time
  - PyInstaller integration
  - Standalone `build_exe.py` script
- Comprehensive error handling for all scenarios
- Verbose logging mode for debugging
- Modular architecture:
  - `core/time_manager.py` - External time verification
  - `core/schedule_manager.py` - Schedule parsing and validation
  - `core/file_locker.py` - Encryption and file management
  - `core/delay_timer.py` - Countdown timer
  - `core/exe_builder.py` - Executable building
  - `utils/logger.py` - Logging utilities

### Documentation
- Complete README.md with usage examples and troubleshooting
- QUICKSTART.md for quick reference
- IMPLEMENTATION.md with technical details and architecture
- PROJECT_SUMMARY.md with project overview
- Inline code comments and docstrings
- example_schedule.json with sample schedule
- sample.txt for testing
- examples.py with interactive usage demonstrations

### Testing
- test_installation.py for verifying setup and functionality
- Sample files for demonstrations
- Error scenario coverage

### Security
- Strong encryption using Fernet (AES-128 in CBC mode with HMAC)
- External time verification prevents local time manipulation
- Random key generation per executable build
- Clear documentation of security limitations
- No plaintext key exposure in logs or CLI

### Features
- Support for Asia/Karachi timezone (PKT)
- 10-second timeout for API requests
- Automatic fallback between APIs
- Clean, formatted output messages
- Progress indicators for long operations
- Help system with detailed usage information

---

## [Unreleased]

### Potential Future Enhancements
- Multi-timezone support
- GUI interface (Tkinter/PyQt)
- Mobile companion application
- Cloud synchronization for encrypted files
- Password protection layer
- TOTP/2FA integration
- Access logging and history
- Schedule editing without re-locking
- Temporary unlock sessions
- Emergency unlock with warning
- Holiday calendar integration
- Date range scheduling
- Binary file support
- In-place file editing
- Schedule templates
- Bulk operations
- Configuration file support
- Plugin system for custom time sources

---

## Version History

### [1.0.0] - 2025-10-26
- Initial public release
- All core features implemented
- Complete documentation
- Tested and verified

---

## Notes

### Versioning
- **Major version** (X.0.0): Breaking changes, major new features
- **Minor version** (1.X.0): New features, backward compatible
- **Patch version** (1.0.X): Bug fixes, minor improvements

### Changelog Categories
- **Added**: New features
- **Changed**: Changes to existing functionality
- **Deprecated**: Features that will be removed
- **Removed**: Removed features
- **Fixed**: Bug fixes
- **Security**: Security improvements

---

**Last Updated**: October 26, 2025  
**Current Version**: 1.0.0  
**Status**: Stable
