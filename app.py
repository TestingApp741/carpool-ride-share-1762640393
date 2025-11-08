from flask import Flask, jsonify, send_from_directory, request
from pathlib import Path
import os
import sys
import argparse
import socket
import logging

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True


@app.route("/")
def serve_smoke_test():
    """
    Serve the smoke-test HTML file to verify UI rendering without static folder dependencies.
    """
    base_dir = Path(__file__).resolve().parent
    filename = "test_index.html"
    file_path = base_dir / filename
    if not file_path.is_file():
        return (
            "<h1>Smoke Test HTML Not Found</h1>"
            "<p>Please ensure 'test_index.html' exists in the application directory.</p>",
            404,
        )
    return send_from_directory(base_dir, filename)


@app.route("/api/health")
def health_check():
    """
    Health check endpoint for automated monitoring.
    Returns JSON status.
    """
    return jsonify({"status": "ok"}), 200


def find_free_port():
    """
    Find a free port on localhost by binding to port 0.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def parse_cli_args():
    """
    Parse command line arguments for host and port.
    """
    parser = argparse.ArgumentParser(description="Run the Carpool Flask backend server.")
    parser.add_argument(
        "--host",
        type=str,
        default=os.getenv("PREVIEW_SERVER_HOST", "127.0.0.1"),
        help="Host IP to bind the server (default: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Port to bind the server (default: env PREVIEW_SERVER_PORT or PORT or random free port)",
    )
    args, unknown = parser.parse_known_args()
    return args.host, args.port


def get_port(cli_port):
    """
    Determine the port to use based on CLI argument, environment variables, or fallback.
    """
    if cli_port is not None:
        return cli_port
    for env_var in ("PREVIEW_SERVER_PORT", "PORT"):
        port_str = os.getenv(env_var)
        if port_str and port_str.isdigit():
            return int(port_str)
    return find_free_port()


def configure_logging():
    """
    Configure logging for the application.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] %(levelname)s in %(module)s: %(message)s",
    )


if __name__ == "__main__":
    configure_logging()
    host, cli_port = parse_cli_args()
    port = get_port(cli_port)
    app.logger.info(f"Starting server on {host}:{port}")
    # Critical: debug=False to avoid multiprocessing semaphore leaks
    app.run(host=host, port=port, debug=False)