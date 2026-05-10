# visions_geom/geometry/bounds.py

from dataclasses import dataclass
from PIL import Image

@dataclass
class Bounds:
    left: int
    top: int
    right: int
    bottom: int

    def as_tuple(self):
        return (self.left, self.top, self.right, self.bottom)

    def width(self):
        return self.right - self.left

    def height(self):
        return self.bottom - self.top
    
    def area(self):
        return self.width() * self.height()
    
    def crop(self, img) -> Image:
        return img.crop(self.as_tuple())

    def shift(self, dx=0, dy=0):
        return Bounds(
            self.left + dx,
            self.top + dy,
            self.right + dx,
            self.bottom + dy
        )

    def inflate(self, dx=2, dy=1):
        return Bounds(
            self.left - dx,
            self.top - dy,
            self.right + dx,
            self.bottom + dy
        )
    
    def to_dict(self):
        return{
            "left": self.left,
            "top": self.top,
            "right": self.right,
            "bottom": self.bottom,
        }
