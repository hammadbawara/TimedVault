# TimedVault - Quick Start Guide

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Quick Test

1. Create a test lock (accessible all day for testing):
```bash
python file_time_locker.py -l sample.txt --title sample --set-week "00:00-23:59"
```

2. View the locked file:
```bash
python file_time_locker.py -v sample
```

3. List all locked files:
```bash
python file_time_locker.py -L
```

## Common Commands

### Lock a file (9 AM - 5 PM, all days)
```bash
python file_time_locker.py -l myfile.txt --title myfile --set-week "09:00-17:00"
```

### Lock with custom schedule (weekdays only)
```bash
python file_time_locker.py -l myfile.txt --title myfile -s "mon:09:00-17:00;tue:09:00-17:00;wed:09:00-17:00;thu:09:00-17:00;fri:09:00-17:00"
```

### Lock with 10-minute delay
```bash
python file_time_locker.py -l myfile.txt --title myfile --set-week "09:00-17:00" --delay 10m
```

### Lock with schedule file
```bash
python file_time_locker.py -l myfile.txt --title myfile -S example_schedule.json
```

### View a locked file
```bash
python file_time_locker.py -v myfile
```

### Build executable
```bash
python file_time_locker.py --build-exe
```
OR
```bash
python build_exe.py
```

## Schedule Format Examples

### Inline schedule:
- `"mon:09:00-17:00"` - Monday 9 AM to 5 PM
- `"mon:09:00-17:00;tue:10:00-15:00"` - Different times for different days
- `"mon:09:00-12:00|14:00-17:00"` - Multiple ranges per day (lunch break)

### Set-week (same time all days):
- `"09:00-17:00"` - 9 AM to 5 PM every day
- `"18:00-23:00"` - 6 PM to 11 PM every day

### JSON file (example_schedule.json):
```json
{
  "monday": ["09:00-17:00"],
  "tuesday": ["09:00-17:00"],
  "wednesday": ["09:00-17:00"],
  "thursday": ["09:00-17:00"],
  "friday": ["09:00-17:00"],
  "saturday": ["10:00-14:00"],
  "sunday": []
}
```

## Delay Format

- `10s` - 10 seconds
- `5m` - 5 minutes
- `2h` - 2 hours

## Important Notes

1. **Internet Required**: Files cannot be unlocked without internet (time verification)
2. **Timezone**: Uses Asia/Karachi timezone (PKT)
3. **File Location**: Locked files are stored in `lockedfiles/` directory
4. **Overwrite**: Use `-o` or `--overwrite` to replace existing locked files

## Troubleshooting

### "Cannot verify external time"
- Check internet connection
- Try verbose mode: `python file_time_locker.py -v myfile --verbose`

### "File already exists"
- Use `--overwrite` flag: `python file_time_locker.py -l myfile.txt -o --set-week "09:00-17:00"`

### File won't unlock during allowed time
- Wait a few minutes (APIs might be slightly different)
- Check verbose output for exact time: `--verbose`

## Getting Help

```bash
python file_time_locker.py --help
```

For detailed documentation, see [README.md](README.md)
