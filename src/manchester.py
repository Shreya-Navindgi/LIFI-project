"""Manchester encoding and framing for the Li-Fi link: pure functions, no GPIO.

REWRITE: the original scripts were lost with the borrowed Raspberry Pi (FN12). This file
re-implements the encoding the report describes (report p. 15, 17; paper IV-B), so it can
be tested without hardware. B1 (transmitter) and B6 (receiver) both import it.

Levels are 0 (LOW, LEDs off) and 1 (HIGH, LEDs on).
"""

# Rule from the report: a 1 is LOW then HIGH, a 0 is HIGH then LOW (IEEE 802.3 convention).
ONE = (0, 1)
ZERO = (1, 0)

# Framing: NOT in the original design (FN9). Added so the receiver can find where the
# message starts (ADR-004). 10101010 gives regular edges to lock on to; 0x7E marks the
# start; one length byte follows, then the message.
PREAMBLE = [1, 0, 1, 0, 1, 0, 1, 0]
SFD = 0x7E
MAX_LEN = 255


def text_to_bits(text):
    """K1 -> bits. 8-bit ASCII, most significant bit first. Printable ASCII only (32-126)."""
    bits = []
    for ch in text:
        code = ord(ch)
        if not 32 <= code <= 126:
            raise ValueError(f"character {ch!r} is not printable ASCII")
        bits += byte_to_bits(code)
    return bits


def byte_to_bits(value):
    return [(value >> (7 - i)) & 1 for i in range(8)]


def bits_to_byte(bits):
    value = 0
    for b in bits:
        value = (value << 1) | b
    return value


def frame(text):
    """Preamble + start byte + length byte + message bits."""
    payload = text_to_bits(text)
    if len(text) > MAX_LEN:
        raise ValueError(f"message longer than {MAX_LEN} characters")
    return PREAMBLE + byte_to_bits(SFD) + byte_to_bits(len(text)) + payload


def encode(bits):
    """K2: bits -> half-bit levels, two per bit."""
    levels = []
    for b in bits:
        levels += ONE if b else ZERO
    return levels


def decode_pairs(levels):
    """K6 -> bits. Each pair of half-bits is one bit; a pair with no mid-bit transition
    (1,1) or (0,0) is invalid and comes back as None. Returns (bits, invalid_positions)."""
    bits, invalid = [], []
    for i in range(0, len(levels) - 1, 2):
        pair = (levels[i], levels[i + 1])
        if pair == ONE:
            bits.append(1)
        elif pair == ZERO:
            bits.append(0)
        else:
            bits.append(None)
            invalid.append(i // 2)
    return bits, invalid


def find_frame(bits):
    """Find the start byte after (part of) the preamble and return (text, info).
    info: start = bit index of the start byte, length, errors (invalid or non-printable).
    Returns (None, info) when no start byte is found or the frame is cut short."""
    sfd = byte_to_bits(SFD)
    for start in range(0, max(0, len(bits) - 16 + 1)):
        if bits[start:start + 8] == sfd:
            length_bits = bits[start + 8:start + 16]
            if None in length_bits or len(length_bits) < 8:
                continue
            length = bits_to_byte(length_bits)
            body = bits[start + 16:start + 16 + 8 * length]
            if len(body) < 8 * length:
                return None, {"start": start, "length": length, "errors": 0, "reason": "cut_short"}
            chars, errors = [], 0
            for k in range(length):
                byte_bits = body[8 * k:8 * k + 8]
                if None in byte_bits:
                    chars.append("?")
                    errors += 1
                    continue
                code = bits_to_byte(byte_bits)
                if 32 <= code <= 126:
                    chars.append(chr(code))
                else:
                    chars.append("?")
                    errors += 1
            return "".join(chars), {"start": start, "length": length, "errors": errors, "reason": None}
    return None, {"start": None, "length": 0, "errors": 0, "reason": "no_start_byte"}


def decode(levels):
    """K6 -> K7 in one call: half-bit levels -> (text or None, info)."""
    bits, invalid = decode_pairs(levels)
    text, info = find_frame(bits)
    if text is not None:                     # pairs after the frame (idle line) don't count
        end = info["start"] + 16 + 8 * info["length"]
        invalid = [p for p in invalid if p < end]
    info["invalid"] = len(invalid)
    info["bits"] = len(bits)
    return text, info
