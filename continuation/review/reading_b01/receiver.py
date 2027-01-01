"""A compact record reader. No raw data, file access, source labels or simulation code."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Packet:
    start: int
    width: int
    threshold: int
    payload: bytes  # maximum, prefix, suffix for confirmed then possible, in 4-bit fields


def decode(packets, threshold, length, total=200):
    if not packets or total < 1 or threshold not in (150, 200):
        raise ValueError('Missing report or unsupported threshold')
    if type(length) is not int or not (1 <= length <= min(packets[0].width, 15)):
        raise ValueError('Unsupported run length')
    best, tail = [0,0], [0,0]
    next_sample = 0
    for p in packets:
        if (p.start != next_sample or p.width != packets[0].width
            or p.threshold != threshold or not isinstance(p.payload, bytes) or len(p.payload) != 3):
            raise ValueError('Packet mismatch')
        next_sample += p.width
        fields = []
        for octet in p.payload:
            fields.extend(divmod(octet, 16))
        if any(a>b for a,b in zip(fields[:3],fields[3:])):
            raise ValueError('Inconsistent bounds')
        for i in (0,1):
            longest, start, end = fields[3*i:3*i+3]
            if max(start,end)>longest or longest>p.width or (
                p.width<=15 and longest==p.width and min(start,end)!=p.width):
                raise ValueError('Inconsistent length')
            best[i]=max(best[i],longest,tail[i]+start)
            tail[i]=end
    if next_sample != total:
        raise ValueError('Incomplete coverage')
    return 'yes' if best[0] >= length else ('no' if best[1] < length else 'open')
