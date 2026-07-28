"""
E2MC Assistant UI Runner

Wrapper to launch the Streamlit web application programmatically.
Used as the target for the e2mc-ui console script entry point.
"""

import os
import sys


def main():
    """Launch the Streamlit application."""
    try:
        from streamlit.web.cli import main as st_main
    except ImportError:
        print(
            "Error: Streamlit is not installed. "
            "Please install it with: pip install e2mc-assistant[ui]"
        )
        sys.exit(1)

    # Determine the path to the app.py file
    app_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.py")

    # Set up sys.argv for streamlit
    sys.argv = [
        "streamlit",
        "run",
        app_path,
        "--server.headless",
        "true",
        "--server.address",
        "localhost",
    ]

    st_main()


if __name__ == "__main__":
    main()
