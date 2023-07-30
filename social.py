from abc import ABC, abstractmethod
from pathlib import Path
import yt_dlp


class Social(ABC):

    def __init__(self, url_files: str, out_folder: str):
        self.url_files = Path(url_files).resolve()
        self.out_folder = Path(out_folder).resolve()

    def download(self):
        with open(self.url_files, "r", encoding="utf-8") as f:
            lines = f.readlines()
        for line in lines:
            self._download_via_url(line.strip())

    @abstractmethod
    def _download_via_url(self, url: str):
        pass


class Youtube(Social):
    def __init__(self, url_files: str, out_folder: str):
        super().__init__(url_files, out_folder)
        ydl_opts = {
            'format': 'ba',
            'outtmpl': f'{self.out_folder}/%(title)s.%(ext)s',
        }
        self.ydl = yt_dlp.YoutubeDL(ydl_opts)

    def _download_via_url(self, url: str):
        self.ydl.download(url)


class Tiktok(Social):
    def _download_via_url(self, url: str):
        pass


class Facebook(Social):
    def _download_via_url(self, url: str):
        pass


def social_factory(social: str, url_files: str, out_folder: str) -> Social:
    if social.lower() == "youtube":
        return Youtube(url_files, out_folder)
    elif social.lower() == "tiktok":
        return Tiktok(url_files, out_folder)
    elif social.lower() == "facebook":
        return Facebook(url_files, out_folder)
    else:
        return Social(url_files, out_folder)
