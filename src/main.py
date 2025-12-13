import json
import logging
import mimetypes
import pathlib
import urllib.parse
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from jinja2 import Environment, FileSystemLoader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

template_env = Environment(loader=FileSystemLoader('.'))


STORAGE_DIR = pathlib.Path('storage')
DATA_FILE = STORAGE_DIR / 'data.json'
PORT = 3000

class HttpHandler(BaseHTTPRequestHandler):

    def do_GET(self) -> None:
        """Handle GET requests."""

        pr_url = urllib.parse.urlparse(self.path)
        file_path = pathlib.Path(pr_url.path[1:])
        logger.info(f'GET request for {pr_url.path}')

        if pr_url.path == '/':
            self.__send_html_file('index.html')
        elif pr_url.path == '/message.html':
            self.__send_html_file('message.html')
        elif pr_url.path == '/read':
            self.render_messages()
        elif file_path.exists():
            self.__send_static(file_path)
        else:
            self.send_error_page(404, f'Resource {pr_url.path} is not found on the server')

    def do_POST(self) -> None:
        """Handle POST requests."""

        logger.info(f'POST request for {self.path}')
        if self.path == '/message':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data_dict = urllib.parse.parse_qs(post_data.decode('utf-8'))
            username = data_dict.get('username', [""])[0].strip()
            message = data_dict.get('message', [""])[0].strip()

            if not username or not message:
                logger.warning(f'Form validation failed - username: "{username}", message: "{message}"')
                self.send_error_page(400, "Both username and message are required!")
                return

            logger.info(f'Received message from {username}')
            self.save_message(username, message)
            self.send_response(302)
            self.send_header('Location', '/')
            self.end_headers()
        else:
            self.send_error_page(404, f'Page {self.path} is Not Found')

    def __send_html_file(self, filename) -> None:
        """Send an HTML file as response.

        :param filename: Name of the HTML file to send.
        """
        try:
            with open(filename, 'rb') as fd:
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(fd.read())
        except FileNotFoundError:
            logger.error(f'File not found: {filename}')
            self.send_error_page(501, 'Not Implemented')

    def __send_static(self, file_path):
        try:
            with open(file_path, 'rb') as fd:
                self.send_response(200)
                mime_type = mimetypes.guess_type(str(file_path))[0] or 'application/octet-stream'
                self.send_header('Content-type', mime_type)
                self.end_headers()
                self.wfile.write(fd.read())
        except FileNotFoundError:
            logger.error(f'Static file not found: {file_path}')
            self.send_error_page(404, 'Not Found')

    def send_error_page(self, status_code, message) -> None:
        """Send an error page as response.

        :param status_code: HTTP status code.
        :param message: Error message to display.
        """
        self.send_response(status_code)
        self.send_header('Content-type', 'text/html')
        self.end_headers()

        try:
            template = template_env.get_template('templates/error.html')
            html_content = template.render(status_code=status_code, message=message)
        except Exception as e:
            logger.error(f'Error rendering error template: {e}')
            html_content = f'<h1>{status_code} {message}</h1>'
        self.wfile.write(html_content.encode('utf-8'))

    def render_messages(self):
        try:
            messages = load_messages()
            template = template_env.get_template('templates/read.html')
            html_content = template.render(messages=messages)
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(html_content.encode('utf-8'))
            logger.info(f'Rendered {len(messages)} messages')
        except Exception as e:
            logger.error(f'Error rendering messages: {e}')
            self.send_error_page(500, f'Internal Server Error: {str(e)}')

    def save_message(self, username, message):
        try:
            STORAGE_DIR.mkdir(exist_ok=True)
            messages = load_messages()
            timestamp = str(datetime.now())
            messages[timestamp] = {
                'username': username,
                'message': message
            }

            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(messages, f, ensure_ascii=False, indent=2)

            logger.info(f'Message saved: {username} at {timestamp}')
        except Exception as e:
            logger.error(f'Error saving message: {e}')

def load_messages() -> dict[str, dict[str, str]]:
    """Load messages from the data file.

    :return: Dictionary of messages.
    """

    if DATA_FILE.exists():
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def run(server_class=HTTPServer, handler_class=HttpHandler):
    """Run the HTTP server."""
    server_address = ('', PORT)
    http = server_class(server_address, handler_class)
    try:
        logger.info(f'Starting server: http://localhost:{PORT}')
        http.serve_forever()
    except KeyboardInterrupt:
        logger.info('Server stopped by user')
        http.server_close()


if __name__ == '__main__':
    run()
