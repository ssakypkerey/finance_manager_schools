#!/usr/bin/env python
"""
Run the FastAPI server

Usage:
    python run.py                    # Run with defaults
    python run.py --host 127.0.0.1   # Custom host
    python run.py --port 8001        # Custom port
"""

import uvicorn
import argparse


def main():
    parser = argparse.ArgumentParser(description="Run School Finance Dashboard API")
    parser.add_argument("--host", default="0.0.0.0", help="Server host")
    parser.add_argument("--port", type=int, default=8000, help="Server port")
    parser.add_argument("--reload", action="store_true", help="Auto-reload on code changes")

    args = parser.parse_args()

    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info",
    )


if __name__ == "__main__":
    main()
