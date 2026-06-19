# Contributing

Contributions are welcome — bug fixes, new notification methods, dashboard improvements, documentation, or additional sensor modules.

## Development Setup

```bash
git clone https://github.com/mprashanth424/IoT-Automatic-Door-System.git
cd IoT-Automatic-Door-System

# Backend (Python 3.9+)
cd backend
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run all tests
cd ..
pytest tests/ -v
```

## Branch Naming

| Type | Pattern | Example |
|------|---------|---------|
| Feature | `feature/<name>` | `feature/fcm-push-notifications` |
| Bug fix | `fix/<name>` | `fix/reed-switch-debounce` |
| Docs | `docs/<name>` | `docs/wiring-diagram` |
| Refactor | `refactor/<name>` | `refactor/notifier-class` |

## Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add Firebase Cloud Messaging push notifications
fix: increase debounce window to 150 ms for noisy reed switch
docs: update wiring guide with GP15 pull-up detail
test: add edge cases for MQTT offline queue
refactor: extract WiFi retry logic to separate function
```

## Pull Request Checklist

- [ ] Tests added or updated for the change
- [ ] `pytest tests/ -v` passes locally
- [ ] `flake8 backend/ tests/` produces no errors
- [ ] README updated if hardware or API changed
- [ ] `docs/hardware-components.md` updated if wiring changed

## Firmware Contributions (MicroPython)

- Test on physical Raspberry Pi Pico W before submitting
- Note MicroPython firmware version used (check `import sys; sys.version`)
- Document new config parameters in `firmware/config.py`
- Keep the main loop non-blocking — avoid `time.sleep()` calls > 100 ms in `poll()`
- Use `time.sleep_ms()` (integer ms) rather than `time.sleep()` (float seconds) in hot paths

## Code Style

**Python / MicroPython:** PEP 8, max line length 100, type hints for public methods.

## Reporting Issues

Include:
1. Hardware setup (Pico W revision, reed switch type, wiring)
2. MicroPython firmware version
3. REPL / serial output showing the error
4. Steps to reproduce
