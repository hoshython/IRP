from dataclasses import dataclass


@dataclass
class RadioStation:
    name: str
    tags: str
    stream_url: str
    favicon: str = ""
