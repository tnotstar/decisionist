"""Main entry point for the COPE decision-support REPL application.

This script parses CLI arguments, initializes structured logging, loads
configuration, instantiates the client, and launches the interactive REPL.
"""

import argparse
import logging
import os
import sys
import structlog

from client import get_chat_client
from config import load_config, ProviderType
from repl import run_repl
from dotenv import load_dotenv

load_dotenv()


def setup_logging(log_file: str) -> None:
    """Configures standard and structured logging.

    All logs are written to the designated file in structured JSON format.

    Args:
        log_file: Path to the file where logs should be appended.
    """
    # Configure the standard logging library to write to a file
    logging.basicConfig(
        filename=log_file,
        filemode="a",
        format="%(message)s",
        level=logging.INFO,
    )

    # Configure structlog to output JSON formatted logs into standard logging
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
    )


def parse_arguments() -> argparse.Namespace:
    """Parses command-line arguments.

    Returns:
        The parsed Namespace containing CLI options.
    """
    parser = argparse.ArgumentParser(
        description="COPE Decision Support REPL Client",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    # Detect default provider based on environment keys
    gemini_key = os.environ.get("GEMINI_API_KEY")
    openai_key = os.environ.get("OPENAI_API_KEY")

    default_provider = None
    if gemini_key and not openai_key:
        default_provider = "gemini"
    elif openai_key and not gemini_key:
        default_provider = "openai"

    parser.add_argument(
        "-p",
        "--provider",
        type=str,
        choices=["gemini", "openai"],
        default=default_provider,
        help="API provider to use. Auto-detected if exactly one API key is set.",
    )

    parser.add_argument(
        "-m",
        "--model",
        type=str,
        default=None,
        help=(
            "Model identifier to run. Defaults: 'gemini-2.5-flash' for gemini, "
            "'gpt-4o' for openai."
        ),
    )

    parser.add_argument(
        "-l",
        "--log-file",
        type=str,
        default="decisionist.log",
        help="File path to write application structured logs.",
    )

    return parser.parse_args()


def main() -> None:
    """Application entry point."""
    args = parse_arguments()

    # If provider is not specified and couldn't be auto-detected, show error
    if not args.provider:
        print(
            "Error: API provider could not be auto-detected. "
            "Please specify either --provider gemini or --provider openai, "
            "and ensure you have set the corresponding GEMINI_API_KEY or "
            "OPENAI_API_KEY environment variables.",
            file=sys.stderr,
        )
        sys.exit(1)

    setup_logging(args.log_file)
    logger = structlog.get_logger(__name__)

    logger.info(
        "app_starting",
        provider=args.provider,
        model=args.model,
        log_file=args.log_file,
    )

    try:
        provider: ProviderType = args.provider
        config = load_config(provider=provider, model=args.model)
        chat_client = get_chat_client(config)

        # Run the interactive REPL
        run_repl(chat_client, config.provider, config.model)

    except Exception as e:
        logger.exception("app_terminated_with_error", error=str(e))
        print(f"Error starting application: {e}", file=sys.stderr)
        sys.exit(1)

    logger.info("app_stopped_cleanly")


if __name__ == "__main__":
    main()
