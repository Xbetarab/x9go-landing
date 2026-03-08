#!/usr/bin/env python3
"""Entry point for the Telegram Automation & Engagement Engine."""

import argparse
import sys

from telegram_engine.cli import main as cli_main


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Multi-Account Telegram Automation & Engagement Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python main.py                          # Use default config\n"
            "  python main.py -c my_config.yaml        # Use custom config\n"
        ),
    )
    parser.add_argument(
        "-c",
        "--config",
        type=str,
        default="config/default_config.yaml",
        help="Path to YAML configuration file (default: config/default_config.yaml)",
    )
    return parser.parse_args()


def main() -> None:
    """Application entry point."""
    args = parse_args()
    try:
        cli_main(config_path=args.config)
    except KeyboardInterrupt:
        print("\nBye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
