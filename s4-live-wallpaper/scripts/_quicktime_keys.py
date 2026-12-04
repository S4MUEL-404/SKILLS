"""QuickTime Keys normalization, adapted from Ariesshin/live-photo (MIT)."""
import struct

def atoms_in(buf: bytes, start: int, end: int):
    """Yield (offset, size, type, header_size) for siblings in [start, end)."""
    pos = start
    while pos + 8 <= end:
        size, typ = struct.unpack(">I4s", buf[pos:pos + 8])
        hsize = 8
        if size == 1:
            size = struct.unpack(">Q", buf[pos + 8:pos + 16])[0]
            hsize = 16
        elif size == 0:
            size = end - pos
        if size < hsize or pos + size > end:
            break
        yield pos, size, typ.decode("latin1"), hsize
        pos += size


APPLE_KEY_ORDER = (
    "com.apple.quicktime.live-photo.auto",
    "com.apple.quicktime.content.identifier",
    "com.apple.quicktime.live-photo.vitality-score",
    "com.apple.quicktime.live-photo.vitality-scoring-version",
    "com.apple.quicktime.make",
    "com.apple.quicktime.model",
    "com.apple.quicktime.software",
    "com.apple.quicktime.creationdate",
)
FFMPEG_BOOKKEEPING_KEYS = {
    "encoder", "major_brand", "minor_version", "compatible_brands",
    # `-metadata creation_time=…` sets the header times, which is wanted, but
    # with use_metadata_tags ffmpeg also stores it as a key of its own.
    "creation_time",
}

# ffmpeg writes this one under a shortened name; Apple's own files (and the
# canonical Key) spell it with the live-photo prefix.
FFMPEG_KEY_ALIASES = {
    "com.apple.quicktime.vitality-scoring-version":
        "com.apple.quicktime.live-photo.vitality-scoring-version",
}

# Apple stores three of the eight keys as typed binary values rather than
# strings (verified against genuine iPhone Live Photos): the data atom's type
# code is 22 (unsigned int), 23 (float32) and 21 (signed int). ffmpeg can only
# write strings into this ilst, so those three are rewritten here.
APPLE_KEY_VALUES = {
    "com.apple.quicktime.live-photo.auto": (22, struct.pack(">B", 1)),
    "com.apple.quicktime.live-photo.vitality-score": (23, struct.pack(">f", 1.0)),
    "com.apple.quicktime.live-photo.vitality-scoring-version":
        (21, struct.pack(">q", 4)),
}

# an mdta ilst entry is: size | index | data_size | 'data' | type | locale | value
DATA_BOX_HEADER = 16


def ilst_entry(index: int, data_type: int, payload: bytes) -> bytes:
    body = struct.pack(">I4sII", DATA_BOX_HEADER + len(payload), b"data",
                       data_type, 0) + payload
    return struct.pack(">I4s", 8 + len(body), struct.pack(">I", index)) + body


def normalise_meta_children(children: bytes) -> bytes:
    """Reorder the Keys/ilst pair into Apple's shape and retype its values.

    `children` is the body of a moov/meta box (hdlr, keys, ilst, ...). The ilst
    entries are addressed by the 1-based position of their key in `keys`, so a
    key may only be removed by renumbering every entry after it - which is what
    this does. Unknown keys are kept (in their original relative order) rather
    than dropped: only ffmpeg's bookkeeping keys are known to be noise.
    """
    keys_box = ilst_box = None
    passthrough = []
    for off, size, typ, _hsize in atoms_in(children, 0, len(children)):
        if typ == "keys":
            keys_box = (off, size)
        elif typ == "ilst":
            ilst_box = (off, size)
        else:
            passthrough.append(children[off:off + size])
    if keys_box is None or ilst_box is None:
        return children

    count = struct.unpack(">I", children[keys_box[0] + 12:keys_box[0] + 16])[0]
    key_entries, pos = [], keys_box[0] + 16
    for _ in range(count):
        entry_size = struct.unpack(">I", children[pos:pos + 4])[0]
        if entry_size < 8 or pos + entry_size > keys_box[0] + keys_box[1]:
            return children                      # unexpected shape: leave as is
        namespace = children[pos + 4:pos + 8]
        raw_name = children[pos + 8:pos + entry_size].decode("utf-8", "replace")
        name = FFMPEG_KEY_ALIASES.get(raw_name, raw_name)
        key_entries.append((name, raw_name, namespace, children[pos:pos + entry_size]))
        pos += entry_size

    ilst_values = {}
    for off, size, _typ, _hsize in atoms_in(children, ilst_box[0] + 8,
                                            ilst_box[0] + ilst_box[1]):
        # the entry index is a binary u32, so it is read as an integer rather
        # than through the decoded atom type.
        index = struct.unpack(">I", children[off + 4:off + 8])[0]
        ilst_values[index] = children[off:off + size]

    paired = [(name, raw_name, namespace, raw, ilst_values[i])
              for i, (name, raw_name, namespace, raw) in enumerate(key_entries, 1)
              if i in ilst_values]
    ordered = [p for p in paired if p[0] in APPLE_KEY_ORDER]
    ordered.sort(key=lambda p: APPLE_KEY_ORDER.index(p[0]))
    ordered += [p for p in paired
                if p[0] not in APPLE_KEY_ORDER
                and p[0] not in FFMPEG_BOOKKEEPING_KEYS]
    if not ordered:
        return children

    def key_entry(name: str, namespace: bytes) -> bytes:
        encoded = name.encode("utf-8")
        return struct.pack(">I4s", 8 + len(encoded), namespace) + encoded

    new_keys = b"".join(raw if name == raw_name else key_entry(name, namespace)
                        for name, raw_name, namespace, raw, _v in ordered)
    keys_atom = (struct.pack(">I4s", 16 + len(new_keys), b"keys")
                 + struct.pack(">I", 0) + struct.pack(">I", len(ordered))
                 + new_keys)
    new_ilst = b""
    for new_index, (name, _raw_name, _ns, _raw, value) in enumerate(ordered, 1):
        typed = APPLE_KEY_VALUES.get(name)
        if typed is not None:
            new_ilst += ilst_entry(new_index, typed[0], typed[1])
        elif value[12:16] == b"data":            # keep the original data box
            new_ilst += (struct.pack(">I4s", len(value),
                                     struct.pack(">I", new_index)) + value[8:])
        else:
            new_ilst += value
    ilst_atom = struct.pack(">I4s", 8 + len(new_ilst), b"ilst") + new_ilst

    return b"".join(passthrough) + keys_atom + ilst_atom
