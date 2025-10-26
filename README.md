# TimedVault - File Time Locker

A secure command-line application that encrypts text files and restricts access based on user-defined weekly schedules and external time validation.

## 🎯 Features

- **Time-Based Access Control**: Lock files that can only be accessed during specific time windows
- **Weekly Scheduling**: Define different access times for each day of the week
- **External Time Verification**: Uses online APIs to prevent local time manipulation
- **Delay Timer**: Add countdown delays before file content is revealed
- **Strong Encryption**: Uses Fernet (AES-128 CBC + HMAC) for secure encryption
- **Offline Protection**: Files cannot be unlocked when internet is unavailable
- **CLI Interface**: Easy-to-use command-line interface with short and long options
- **Executable Building**: Create standalone executables with embedded encryption keys

## 📋 Requirements

- Python 3.7+
- Required packages:
  ```
  cryptography
  requests
  ```

Install dependencies:
```bash
pip install cryptography requests
```

## 🚀 Quick Start

### 1. Lock a File

Lock a file with a simple schedule (9 AM to 5 PM, all days):
```bash
python file_time_locker.py --lock notes.txt --title notes --set-week "09:00-17:00"
```

Lock with a custom schedule:
```bash
python file_time_locker.py -l notes.txt -s "mon:09:00-17:00;tue:10:00-15:00;fri:12:00-16:00"
```

Lock with a delay timer (10 minutes):
```bash
python file_time_locker.py -l notes.txt --set-week "09:00-17:00" --delay 10m
```

### 2. View a Locked File

```bash
python file_time_locker.py --view notes
```

### 3. List All Locked Files

```bash
python file_time_locker.py --list
```

## 📖 Command Reference

### Main Actions

| Option | Short | Description |
|--------|-------|-------------|
| `--lock FILE` | `-l` | Lock a text file |
| `--view TITLE` | `-v` | View/unlock a locked file |
| `--list` | `-L` | List all locked files |

### Locking Options

| Option | Short | Description |
|--------|-------|-------------|
| `--title NAME` | | Custom title for locked file (default: filename) |
| `--schedule STR` | `-s` | Schedule string (see format below) |
| `--schedule-file FILE` | `-S` | JSON file with schedule |
| `--set-week TIMES` | | Apply same schedule to all days |
| `--delay TIME` | `-d` | Delay before showing content (e.g., 10s, 5m, 2h) |
| `--notes TEXT` | | Optional notes for the file |
| `--overwrite` | `-o` | Overwrite existing locked file |

### Build Options

| Option | Description |
|--------|-------------|
| `--build-exe` | Build executable with embedded key |
| `--gen-key` | Generate a new Fernet key (dev only) |

### General Options

| Option | Short | Description |
|--------|-------|-------------|
| `--verbose` | `-V` | Enable verbose output |
| `--help` | `-h` | Show help message |
| `--version` | | Show version |

## 📅 Schedule Formats

### 1. Inline Schedule String

Use semicolons (`;`) to separate days, colons (`:`) to specify times, and pipes (`|`) for multiple time ranges:

```bash
# Single time range per day
--schedule "mon:09:00-17:00;tue:09:00-17:00;fri:10:00-15:00"

# Multiple time ranges per day
--schedule "mon:09:00-12:00|14:00-17:00;tue:10:00-15:00"
```

Day abbreviations:
- `mon`, `tue`, `wed`, `thu`, `fri`, `sat`, `sun`

### 2. Schedule JSON File

Create a JSON file (e.g., `schedule.json`):

```json
{
  "monday": ["09:00-17:00"],
  "tuesday": ["09:00-12:00", "14:00-18:00"],
  "wednesday": ["09:00-17:00"],
  "thursday": ["09:00-17:00"],
  "friday": ["09:00-15:00"],
  "saturday": ["10:00-14:00"],
  "sunday": []
}
```

Use it:
```bash
python file_time_locker.py -l notes.txt -S schedule.json
```

### 3. Set-Week Format

Apply the same schedule to all days:

```bash
python file_time_locker.py -l notes.txt --set-week "09:00-17:00"
```

## ⏱️ Delay Timer Format

Delay timers can be specified in seconds, minutes, or hours:

- `10s` - 10 seconds
- `5m` - 5 minutes
- `2h` - 2 hours
- `30` - 30 seconds (plain number = seconds)

Example:
```bash
python file_time_locker.py -l diary.txt --set-week "20:00-23:00" --delay 10m
```

## 🔒 Time Verification

The application uses external time APIs to prevent local time manipulation:

**Primary API**: `https://timeapi.io/api/time/current/zone?timeZone=Asia%2FKarachi`

**Backup API**: `https://worldtimeapi.org/api/timezone/Asia/Karachi`

**Offline Behavior**: If both APIs are unreachable, the application will **refuse to unlock files** and display:
```
Error: Cannot verify external time — unlocking disabled offline.
```

## 🔐 Encryption Details

- **Algorithm**: Fernet (symmetric encryption)
  - AES-128 in CBC mode
  - HMAC for authentication
- **Key Storage**: Master key is hardcoded in source (replaced during build)
- **File Format**: Encrypted JSON containing metadata and content
- **Storage Location**: `lockedfiles/{title}.enc`

### File Structure

Each locked file contains:
```json
{
  "meta": {
    "title": "notes",
    "locked_at": "2025-10-26T11:34:54+00:00",
    "schedule": { "monday": ["09:00-17:00"], ... },
    "delay": "10m",
    "notes": "Personal notes"
  },
  "content": "The actual file content here..."
}
```

## 🏗️ Building Executable

### Build Process

1. Generate executable with embedded random key:
```bash
python file_time_locker.py --build-exe
```

2. The script will:
   - Generate a new random Fernet key
   - Create a build version with embedded key
   - Install PyInstaller (if needed)
   - Compile to standalone executable
   - Clean up temporary files

3. Find your executable:
   - Location: `dist/file_time_locker.exe`

### Build Script Details

The build process:
1. Generates a new encryption key with `Fernet.generate_key()`
2. Replaces the placeholder in source code
3. Runs `pyinstaller --onefile file_time_locker.py`
4. Creates a standalone executable

### Security Considerations

⚠️ **Important Security Notes**:

1. **Reverse Engineering**: Even with obfuscation, compiled executables can be reverse-engineered to extract the embedded key
2. **Key Security**: The master key is embedded in the executable and can potentially be extracted by determined attackers
3. **Use Case**: This tool is best suited for:
   - Personal time management
   - Self-discipline enforcement
   - Non-critical data with time-based access needs
4. **Not Suitable For**: 
   - Protecting highly sensitive data
   - Security against sophisticated attackers
   - Compliance-regulated data storage

### Additional Hardening (Optional)

For enhanced protection (still not foolproof):

1. **Nuitka Compilation**:
```bash
pip install nuitka
python -m nuitka --standalone --onefile file_time_locker_build.py
```

2. **PyArmor Obfuscation**:
```bash
pip install pyarmor
pyarmor obfuscate file_time_locker.py
```

## 📂 Project Structure

```
TimedVault/
├── file_time_locker.py          # Main entry point
├── core/
│   ├── __init__.py
│   ├── time_manager.py          # External time API handling
│   ├── schedule_manager.py      # Schedule parsing and validation
│   ├── file_locker.py           # Encryption/decryption
│   ├── delay_timer.py           # Countdown timer
│   └── exe_builder.py           # Executable building
├── utils/
│   ├── __init__.py
│   └── logger.py                # Logging utilities
├── lockedfiles/                 # Encrypted files storage (auto-created)
├── example_schedule.json        # Example schedule file
└── README.md                    # This file
```

## 🎯 Example Use Cases

### 1. Study Material Lock

Lock study materials to only be accessible during study hours:
```bash
python file_time_locker.py -l study_notes.txt --title study --set-week "18:00-22:00"
```

### 2. Weekend Reading

Lock a book/document for weekend reading only:
```bash
python file_time_locker.py -l book.txt -s "sat:10:00-20:00;sun:10:00-20:00"
```

### 3. Timed Journal Entry

Lock journal with 10-minute delay (thinking time):
```bash
python file_time_locker.py -l journal.txt --set-week "20:00-23:00" --delay 10m
```

### 4. Work Hours Access

Lock work documents to work hours only:
```bash
python file_time_locker.py -l work_doc.txt -s "mon:09:00-17:00;tue:09:00-17:00;wed:09:00-17:00;thu:09:00-17:00;fri:09:00-15:00"
```

## 🔍 Error Messages

| Error | Meaning |
|-------|---------|
| `ERROR: File not found` | Input file doesn't exist |
| `ERROR: Cannot verify external time — unlocking disabled offline` | No internet connection |
| `ERROR: File corrupted or wrong key` | Decryption failed |
| `ERROR: Invalid schedule format` | Schedule syntax is incorrect |
| `ERROR: Invalid delay format. Use 10s/10m/2h` | Delay string is malformed |
| `File already exists. Use --overwrite to replace` | Locked file exists, need `-o` flag |

## 🐛 Troubleshooting

### "Cannot verify external time" when online

- Check firewall settings
- Verify API endpoints are accessible
- Try verbose mode: `--verbose`

### Files won't decrypt

- Ensure you're using the same executable/script that created them
- Check if the master key was changed
- Verify file isn't corrupted

### Build fails

- Ensure PyInstaller is installed: `pip install pyinstaller`
- Check Python version (3.7+ required)
- Try manual PyInstaller: `pyinstaller --onefile file_time_locker.py`

## 📝 Development

### Generate a Test Key

```bash
python file_time_locker.py --gen-key
```

### Enable Verbose Logging

```bash
python file_time_locker.py -v notes --verbose
```

### Testing

Create a test file and lock it:
```bash
echo "This is a test" > test.txt
python file_time_locker.py -l test.txt --set-week "00:00-23:59" --title test
python file_time_locker.py -v test
```

## 📜 License

This project is provided as-is for educational and personal use.

## ⚠️ Disclaimer

This tool is designed for personal time management and self-discipline. It is **not** a professional security solution. The encryption can potentially be bypassed by:
- Reverse engineering the executable
- Extracting the embedded key
- Modifying system time (mitigated but not impossible)
- Accessing the Python source code

Use only for non-critical data where time-based access control is the primary goal, not absolute security.

## 🤝 Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## 📧 Support

For issues and questions, please open an issue on the project repository.

---

**Version**: 1.0.0  
**Timezone**: Asia/Karachi (PKT)  
**Python**: 3.7+
