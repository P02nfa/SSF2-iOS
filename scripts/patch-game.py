#!/usr/bin/env python3
"""Enable the sequential loader and request 60 FPS in the pinned portable movie."""
import hashlib
from pathlib import Path
import struct
import sys
import zlib

SOURCE_SHA256 = '0090ce15936bd138a9ccb40e26e08e28c80e1602db59282cd3404cb441907811'
TARGET_FRAME_RATE = 60
# ResourceManager class initializer: debug(multimode), findproperty(multimode),
# pushtrue, setproperty(multimode), debug(optimizeMemory). Only pushtrue changes.
INITIALIZER = bytes.fromhex('ef011f0a475e16266116ef01200b4b')


def frame_rate_offset(body: bytes) -> int:
    """Return the SWF FrameRate field offset after its variable-length RECT."""
    if not body:
        raise ValueError('SWF body is empty')
    nbits = body[0] >> 3
    rect_size = (5 + 4 * nbits + 7) // 8
    if rect_size + 4 > len(body):
        raise ValueError('SWF RECT or frame header is truncated')
    return rect_size


def patch(source: bytes) -> bytes:
    if hashlib.sha256(source).hexdigest() != SOURCE_SHA256:
        raise ValueError('Unexpected portable movie; refusing to patch an unverified build')
    if source[:3] != b'CWS':
        raise ValueError('Expected zlib-compressed SWF')
    body = bytearray(zlib.decompress(source[8:]))
    if len(body) + 8 != struct.unpack('<I', source[4:8])[0] or body.count(INITIALIZER) != 1:
        raise ValueError('Unexpected ResourceManager initializer')

    # SWF FrameRate is an unsigned 8.8 fixed-point value immediately after RECT.
    rate_offset = frame_rate_offset(body)
    body[rate_offset:rate_offset + 2] = struct.pack('<H', TARGET_FRAME_RATE * 256)
    body[body.index(INITIALIZER) + 7] = 0x27  # AVM2 pushfalse; same instruction length/stack effect.
    return source[:8] + zlib.compress(body, 9)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Usage: patch-game.py original.swf output.swf')
    result = patch(Path(sys.argv[1]).read_bytes())
    Path(sys.argv[2]).write_bytes(result)
    print('Enabled sequential loading and set the SWF frame-rate header to 60 FPS; SHA256 ' + hashlib.sha256(result).hexdigest())
