import os
import tempfile
import unittest
from unittest.mock import patch

from fetch import download_file_http, safe_path, safe_urlretrieve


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

    @patch("fetch.requests.get")
    def test_http_download_disables_redirects(self, mock_get):
        mock_get.return_value.raise_for_status.return_value = None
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


if __name__ == "__main__":
    unittest.main()
