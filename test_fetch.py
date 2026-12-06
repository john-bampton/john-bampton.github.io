import os
import tempfile
import unittest
from unittest.mock import patch

from fetch import get_remote_timestamp, safe_path, safe_urlretrieve


class SafeDownloadTests(unittest.TestCase):
    def test_rejects_non_http_schemes(self):
        for url in ("file:///etc/passwd", "ftp://example.com/avatar.png"):
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    safe_urlretrieve(url, "./docs/test.png")

    def test_rejects_destination_outside_site_directory(self):
        with tempfile.TemporaryDirectory() as outside:
            destination = os.path.join(outside, "test.png")
            with self.assertRaises(ValueError):
                safe_path(destination)

    def test_rejects_destination_through_symlink(self):
        os.makedirs("./docs", exist_ok=True)
        with tempfile.TemporaryDirectory() as outside:
            symlink = "./docs/outside-link"
            try:
                os.symlink(outside, symlink)
                with self.assertRaises(ValueError):
                    safe_path(os.path.join(symlink, "test.png"))
            finally:
                if os.path.islink(symlink):
                    os.unlink(symlink)

    @patch("fetch.requests.get")
    def test_http_download_disables_redirects(self, mock_get):
        mock_get.return_value.raise_for_status.return_value = None
        mock_get.return_value.status_code = 200
        mock_get.return_value.iter_content.return_value = [b"avatar"]

        os.makedirs("./docs", exist_ok=True)
        with tempfile.TemporaryDirectory(dir="./docs") as directory:
            destination = os.path.join(directory, "avatar.png")
            safe_urlretrieve(
                "https://avatars.example.com/avatar.png",
                destination,
                timeout=5,
            )

            mock_get.assert_called_once()
            self.assertFalse(mock_get.call_args.kwargs["allow_redirects"])

    @patch("fetch.requests.get")
    def test_http_download_rejects_redirect_response(self, mock_get):
        mock_get.return_value.status_code = 302
        os.makedirs("./docs", exist_ok=True)

        with tempfile.TemporaryDirectory(dir="./docs") as directory:
            destination = os.path.join(directory, "avatar.png")
            with self.assertRaises(ValueError):
                safe_urlretrieve(
                    "https://avatars.example.com/avatar.png",
                    destination,
                )

    @patch("fetch.requests.head")
    def test_timestamp_request_rejects_non_http_and_disables_redirects(self, mock_head):
        with self.assertRaises(ValueError):
            get_remote_timestamp("file:///etc/passwd")
        mock_head.assert_not_called()

        mock_head.return_value.status_code = 200
        mock_head.return_value.headers = {}
        get_remote_timestamp("https://avatars.example.com/avatar.png")
        mock_head.assert_called_once()
        self.assertFalse(mock_head.call_args.kwargs["allow_redirects"])


if __name__ == "__main__":
    unittest.main()
