from typing import Protocol

import requests

from app.errors import (
    DownloadConnectionError,
    DownloadError,
    DownloadTimeOutError,
    ResourceNotFoundError,
)


class DownloaderProtocol(Protocol):
    def download(self, url: str) -> int: ...


class RequestsDownloader:
    def download(self, url: str) -> int:
        try:
            with requests.get(url, stream=True, timeout=10) as response:
                response.raise_for_status()
                size = 0

                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    size += len(chunk)

                return size
        except requests.HTTPError as error:
            status_code = error.response.status_code
            if status_code == 404:
                raise ResourceNotFoundError("Ресурс не найден") from error

            raise DownloadError(f"Ошибка: {status_code}") from error

        except requests.Timeout as error:
            raise DownloadTimeOutError("Время запроса истекло") from error

        except requests.RequestException as error:
            raise DownloadConnectionError("Не удается установить соединение") from error
