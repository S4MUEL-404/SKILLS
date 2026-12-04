"""Build the Duo-tested Live Photo wallpaper container from a motion clip."""
import argparse
import ctypes
from fractions import Fraction
import json
import os
from pathlib import Path
import plistlib
from struct import pack, pack_into, unpack_from
import subprocess
import tempfile
import uuid
import zipfile

import _wallpaper_metadata as wallpaper
from _quicktime_keys import normalise_meta_children

KEY_TIME = 1.8
KEY_TICK = 1080


def require(condition, message):
    if not condition:
        raise ValueError(message)


def box(kind,body):
    return pack('>I4s',8+len(body),kind)+body


def full(kind,version,flags,body):
    return box(kind,bytes([version])+flags.to_bytes(3,'big')+body)


def probe(path,*args):
    return json.loads(subprocess.check_output(['ffprobe','-v','error',*args,'-of','json',path]))


def make_exif(identity, width, height):
    value=identity+b'\0'
    maker=b'Apple iOS\0\0\x01MM'+pack('>HHHII',1,17,2,len(value),32)+pack('>I',0)+value

    def entry(tag,kind,count,value):
        return pack('>HHI',tag,kind,count)+value

    def directory(entries):
        return pack('>H',len(entries))+b''.join(entries)+pack('>I',0)

    exif_offset=38
    maker_offset=80
    d0=directory([entry(0x0112,3,1,pack('>HH',1,0)),
                  entry(0x8769,4,1,pack('>I',exif_offset))])
    exif=directory([entry(0x927C,7,len(maker),pack('>I',maker_offset)),
                    entry(0xA002,4,1,pack('>I',width)),
                    entry(0xA003,4,1,pack('>I',height))])
    require(8+len(d0)==exif_offset and exif_offset+len(exif)==maker_offset, "Invalid EXIF offsets")
    return b'\0'*4+b'MM'+pack('>HI',42,8)+d0+exif+maker


def make_heic(coded, path, identity, width, height):
    matches=[p for p in probe(coded,'-select_streams','v:0','-show_packets')['packets']
             if int(p['pts'])==KEY_TICK and 'K' in p['flags']]
    require(len(matches)==1, "Expected one HEVC keyframe at 1.800 s")
    packet=matches[0]
    source=coded.read_bytes()
    start=int(packet['pos'])
    sample=source[start:start+int(packet['size'])]
    p=source.index(b'hvcC')-4
    codec=source[p:p+unpack_from('>I',source,p)[0]]
    exif=make_exif(identity,width,height)
    ftyp=box(b'ftyp',b'heic'+pack('>I',0)+b'mif1heic')
    props=box(b'ipco',codec+full(b'ispe',0,0,pack('>II',width,height))+
              full(b'pixi',0,0,b'\x03\x08\x08\x08')+
              box(b'colr',b'nclx'+pack('>HHHB',1,1,1,0)))
    ipma=full(b'ipma',0,0,pack('>IH',1,1)+bytes([4,0x81,2,3,4]))
    iinf=full(b'iinf',0,0,pack('>H',2)+
              full(b'infe',2,0,pack('>HH4s',1,0,b'hvc1')+b'Cover\0')+
              full(b'infe',2,0,pack('>HH4s',2,0,b'Exif')+b'Exif\0'))
    iref=full(b'iref',0,0,box(b'cdsc',pack('>HHH',2,1,1)))

    def meta(offset):
        locations=b'\x44\x00'+pack('>H',2)
        for item,position,length in [(1,offset,len(sample)),(2,offset+len(sample),len(exif))]:
            locations+=pack('>HHHII',item,0,1,position,length)
        return full(b'meta',0,0,
                    full(b'hdlr',0,0,pack('>I4sIII',0,b'pict',0,0,0)+b'\0')+
                    full(b'pitm',0,0,pack('>H',1))+full(b'iloc',0,0,locations)+
                    iinf+iref+box(b'iprp',props+ipma))

    path.write_bytes(ftyp+meta(len(ftyp)+len(meta(0))+8)+box(b'mdat',sample+exif))


def move_keys(path):
    data=bytearray(path.read_bytes())
    movie=wallpaper.find_top_level(data,b'moov')
    user=wallpaper.find_child(data,movie,b'udta')
    meta=next(b for b in wallpaper.child_boxes(data,user) if b.kind==b'meta')
    keyboxes=normalise_meta_children(bytes(data[meta.data_offset+4:meta.end]))
    moved=box(b'meta',keyboxes)
    data[user.offset:user.end]=moved
    pack_into('>I',data,movie.offset,movie.size-user.size+len(moved))
    path.write_bytes(data)


def adjust_still_marker(path):
    data=bytearray(path.read_bytes())
    moov=wallpaper.find_top_level(data,b'moov')
    tracks=wallpaper.child_boxes(data,moov)
    still,=[track for track in tracks if track.kind==b'trak' and
            wallpaper.STILL_IMAGE_TIME_KEY in data[track.offset:track.end]]
    require(wallpaper.movie_timescale(data,moov)==600, "Expected MOV timescale of 600")
    wallpaper.set_metadata_edit_list(data,still,1,KEY_TICK)
    wallpaper.set_track_duration(data,still,KEY_TICK+1)
    path.write_bytes(data)


def validate_heic(path, identity, width, height):
    class HeifError(ctypes.Structure):
        _fields_=[('code',ctypes.c_int),('subcode',ctypes.c_int),('message',ctypes.c_char_p)]

    lib=ctypes.CDLL('libheif.so.1')
    lib.heif_context_alloc.restype=ctypes.c_void_p
    lib.heif_context_read_from_file.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_void_p]
    lib.heif_context_read_from_file.restype=HeifError
    lib.heif_context_get_primary_image_handle.argtypes=[ctypes.c_void_p,ctypes.POINTER(ctypes.c_void_p)]
    lib.heif_context_get_primary_image_handle.restype=HeifError
    lib.heif_image_handle_get_list_of_metadata_block_IDs.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.POINTER(ctypes.c_uint32),ctypes.c_int]
    lib.heif_image_handle_get_metadata_size.argtypes=[ctypes.c_void_p,ctypes.c_uint32]
    lib.heif_image_handle_get_metadata_size.restype=ctypes.c_size_t
    lib.heif_image_handle_get_metadata.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_void_p]
    lib.heif_image_handle_get_metadata.restype=HeifError
    lib.heif_image_handle_release.argtypes=[ctypes.c_void_p]
    lib.heif_context_free.argtypes=[ctypes.c_void_p]
    ctx=lib.heif_context_alloc()
    require(lib.heif_context_read_from_file(ctx,os.fsencode(path),None).code==0, "HEIC could not be opened by libheif")
    handle=ctypes.c_void_p()
    require(lib.heif_context_get_primary_image_handle(ctx,ctypes.byref(handle)).code==0, "HEIC primary image missing")
    item=ctypes.c_uint32()
    require(lib.heif_image_handle_get_list_of_metadata_block_IDs(handle,b'Exif',ctypes.byref(item),1)==1, 'HEIC EXIF missing')
    metadata=ctypes.create_string_buffer(lib.heif_image_handle_get_metadata_size(handle,item))
    require(lib.heif_image_handle_get_metadata(handle,item,metadata).code==0, "HEIC EXIF could not be read")
    require(metadata.raw==make_exif(identity,width,height), "HEIC EXIF or identity mismatch")
    lib.heif_image_handle_release(handle)
    lib.heif_context_free(ctx)

def encode(source, output, identity, width, height, overlay, overlay_y):
    filters = f"scale={width}:{height}:flags=lanczos,setsar=1,fps=60,format=yuv420p"
    command = ["ffmpeg", "-y", "-v", "error", "-threads", "3", "-i", str(source)]
    if overlay:
        command += ["-framerate", "60", "-i", str(overlay),
                    "-filter_complex_threads", "2", "-filter_complex",
                    f"[0:v]{filters}[base];[base][1:v]overlay=0:{overlay_y}:format=yuv420:shortest=1"]
    else:
        command += ["-map", "0:v:0", "-vf", filters]
    command += [
        "-t", "2", "-an", "-map_metadata", "-1", "-c:v", "libx265", "-preset", "fast",
        "-crf", "14", "-profile:v", "main", "-tag:v", "hvc1", "-force_key_frames", str(KEY_TIME),
        "-x265-params", "pools=3:frame-threads=2:bframes=0:keyint=120:min-keyint=1:scenecut=0:open-gop=0:repeat-headers=0:info=0:log-level=error",
        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
        "-color_trc", "bt709", "-video_track_timescale", "600", "-movie_timescale", "600",
        "-movflags", "use_metadata_tags+write_colr", "-metadata",
        "com.apple.quicktime.content.identifier="+identity.decode(), str(output),
    ]
    subprocess.run(command, check=True)


def validate_movie(path, identity, width, height):
    info = probe(path, "-show_streams", "-show_format")
    video, *timed = info["streams"]
    fields = ("width", "height", "codec_tag_string", "profile", "r_frame_rate", "time_base", "nb_frames")
    require(tuple(video[key] for key in fields)==(width,height,"hvc1","Main","60/1","1/600","120"),
            "Expected exact dimensions and a 120-frame 60 fps HEVC Main video")
    require([(x["codec_tag_string"],x["nb_frames"]) for x in timed]==[("mebx","120"),("mebx","1")],
            "Live Photo metadata track layout is incomplete")
    require(info["format"]["tags"]["com.apple.quicktime.content.identifier"]==identity.decode(),
            "MOV identity does not match the HEIC")
    marker, = probe(path, "-select_streams", "d:1", "-show_packets")["packets"]
    require(int(marker["pts"])==KEY_TICK and int(marker["size"])==89, "Wrong key photo timestamp")
    content = path.read_bytes()
    require(unpack_from(">IIb",content,int(marker["pos"]))==(9,1,-1), "Invalid still-image-time sample")
    for key in (b"live-photo-info", b"live-photo-still-image-transform", b"still-image-time"):
        require(b"com.apple.quicktime."+key in content, f"Missing {key.decode()}")
    require(content.count(pack(">I4sI",12,b"cdsc",1))==2, "Missing video track references")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(path),"-map","0:v:0","-f","null","-"],check=True)


def validate_source(source, width, height):
    streams = probe(source, "-select_streams", "v:0", "-show_streams")["streams"]
    require(streams, "Source must contain a video stream")
    stream = streams[0]
    ratio = Fraction(stream["width"], stream["height"])
    sample_ratio = stream.get("sample_aspect_ratio")
    if sample_ratio and sample_ratio not in {"0:1", "N/A"}:
        ratio *= Fraction(sample_ratio.replace(":", "/"))
    rotation = next((entry["rotation"] for entry in stream.get("side_data_list", [])
                     if "rotation" in entry), 0)
    require(rotation % 90 == 0, "Flatten the source rotation before packaging")
    if rotation % 180:
        ratio = 1 / ratio
    require(abs(ratio / Fraction(width, height) - 1) < Fraction(1, 200),
            "Crop the source to the target display aspect ratio first")
    duration = stream.get("duration")
    if duration and duration != "N/A":
        require(Fraction(duration) >= 2, "Source video must be at least 2 seconds long")


def validate_overlay(overlay, width, available_height):
    streams = probe(overlay, "-f", "image2", "-framerate", "60", "-select_streams", "v:0",
                    "-count_packets", "-show_entries", "stream=width,height,nb_read_packets")["streams"]
    require(streams and streams[0].get("nb_read_packets") == "120",
            "Overlay must contain exactly 120 consecutive frames")
    stream = streams[0]
    require(stream["width"] == width and stream["height"] <= available_height,
            "Overlay must match the canvas width and fit below the selected y position")


def make_package(source, output, width, height, overlay, overlay_y):
    require(source.is_file(), f"Source file missing: {source}")
    require(output.suffix.lower()==".zip", "Output must be a .zip enclosing a .pvt bundle")
    require(width>0 and height>0 and width%2==height%2==0, "Dimensions must be positive and even")
    require(0<=overlay_y<height, "Overlay y must be inside the canvas")
    require(not output.exists(), f"Output already exists: {output}")
    validate_source(source, width, height)
    if overlay:
        validate_overlay(overlay, width, height - overlay_y)
    output.parent.mkdir(parents=True,exist_ok=True)
    identity = str(uuid.uuid4()).upper().encode("ascii")
    name = output.stem.removesuffix("_PVT")
    with tempfile.TemporaryDirectory(prefix="s4-live-") as directory:
        work = Path(directory)
        base = work/"base.mov"
        mov = work/f"{name}.mov"
        heic = work/f"{name}.heic"
        encode(source,base,identity,width,height,overlay,overlay_y)
        # Use the independently decodable video sample itself as the cover payload.
        make_heic(base,heic,identity,width,height)
        validate_heic(heic,identity,width,height)
        wallpaper.strip_hvc1_prefix_sei(base)
        wallpaper.add_hvc1_track_aperture(base)
        wallpaper.prepare_wallpaper_video(base,mov)
        adjust_still_marker(mov)
        move_keys(mov)
        validate_movie(mov,identity,width,height)
        # Confirm the packaged HEIC also decodes, beyond checking its EXIF block.
        subprocess.run(["magick",str(heic),"-resize","360x360",str(work/"decoded.png")],check=True)
        bundle = f"{name}.pvt"
        with tempfile.NamedTemporaryFile(prefix=".s4-live-",suffix=".zip",dir=output.parent,delete=False) as tmp:
            staged = Path(tmp.name)
        try:
            with zipfile.ZipFile(staged,"w",zipfile.ZIP_DEFLATED) as archive:
                archive.mkdir(bundle)
                for path in (mov,heic):
                    archive.write(path,f"{bundle}/{path.name}")
                archive.writestr(f"{bundle}/metadata.plist",
                    plistlib.dumps({"PFVideoComplementMetadataVersionKey":"1"}))
            with zipfile.ZipFile(staged) as archive:
                require(archive.testzip() is None,"Packaged files failed CRC verification")
            os.link(staged,output)
        finally:
            staged.unlink(missing_ok=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path,help="A motion clip at least two seconds long")
    parser.add_argument("output",type=Path,help="New destination ZIP")
    parser.add_argument("--width",type=int,default=1398)
    parser.add_argument("--height",type=int,default=2034)
    parser.add_argument("--overlay",help="Optional 120-frame RGBA PNG pattern such as frames/%%03d.png")
    parser.add_argument("--overlay-y",type=int,default=0)
    args=parser.parse_args()
    try:
        make_package(args.source,args.output,args.width,args.height,args.overlay,args.overlay_y)
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError, wallpaper.MovPreparationError) as exc:
        parser.exit(1, f"Live Photo export failed: {exc}\n")
    print(f"{args.output} | {args.width} × {args.height}, 2 s, 60 fps, key photo {KEY_TIME:.2f} s")


if __name__=="__main__":
    main()
