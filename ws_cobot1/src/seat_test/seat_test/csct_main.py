"""Compatibility entry point for the scan now provided by seat_inspection."""

from seat_inspection.csct_main import main


if __name__ == '__main__':
    raise SystemExit(main())
