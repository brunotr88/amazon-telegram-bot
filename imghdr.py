"""
Compatibility module for imghdr functionality in Python 3.13+
Provides minimal implementation to support python-telegram-bot
"""

import struct
from io import BytesIO


def what(file, h=None):
    """Determine image type based on file content"""
    if h is None:
        if hasattr(file, 'read'):
            h = file.read(32)
            file.seek(0)
        else:
            with open(file, 'rb') as f:
                h = f.read(32)

    if not h:
        return None

    # Check for common image formats
    if h.startswith(b'\xff\xd8\xff'):
        return 'jpeg'
    elif h.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'png'
    elif h.startswith(b'GIF87a') or h.startswith(b'GIF89a'):
        return 'gif'
    elif h.startswith(b'RIFF') and h[8:12] == b'WEBP':
        return 'webp'
    elif h.startswith(b'BM'):
        return 'bmp'
    elif h.startswith(b'\x00\x00\x01\x00') or h.startswith(b'\x00\x00\x02\x00'):
        return 'ico'

    return None


def test_jpeg(h, f):
    """Test for JPEG image format"""
    if h.startswith(b'\xff\xd8\xff'):
        return 'jpeg'
    return None


def test_png(h, f):
    """Test for PNG image format"""
    if h.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'png'
    return None


def test_gif(h, f):
    """Test for GIF image format"""
    if h.startswith(b'GIF87a') or h.startswith(b'GIF89a'):
        return 'gif'
    return None


def test_webp(h, f):
    """Test for WebP image format"""
    if h.startswith(b'RIFF') and len(h) >= 12 and h[8:12] == b'WEBP':
        return 'webp'
    return None


def test_bmp(h, f):
    """Test for BMP image format"""
    if h.startswith(b'BM'):
        return 'bmp'
    return None


def test_ico(h, f):
    """Test for ICO image format"""
    if h.startswith(b'\x00\x00\x01\x00') or h.startswith(b'\x00\x00\x02\x00'):
        return 'ico'
    return None


# List of test functions
tests = [
    test_jpeg,
    test_png,
    test_gif,
    test_webp,
    test_bmp,
    test_ico,
]