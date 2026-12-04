# Lock Screen Specification

## Canvas and composition

| Target | Width × height |
| --- | ---: |
| iPhone Duo outer display, portrait | 1398 × 2034 |
| iPhone Duo inner display, unfolded landscape | 2670 × 1878 |

The source workflow records successful pairing and wake animation on the user's Duo outer display running iOS 27. Use the listed inner-display dimensions as the production target and verify playback on the device. For other phones, check Apple's pixel specifications. Crop proportionally and recompose the whole scene for the target canvas. A separate high-resolution still can be twice the width and height when requested. Keep the Live Photo at the target dimensions.

Align the subject with the clock and controls using a real Lock Screen screenshot when available. A successful outer-display composition used a clock centered near 42% of the width, a darker upper area, a lower focal point, and reduced brightness over roughly the right quarter. Adapt these positions to each screenshot. Give the source, packaged cover, and new export distinct names.

## Wake motion

Use visible local movement in the short wake window. For example, sweep a bright arc diagonally across the subject, then let the reflection settle back to the original composition. A small global brightness increase or subtle zoom may be difficult to see. When comparing versions, inspect the actual frames in the wake window.

The default is 2 seconds at 60 fps with 120 frames. The key photo is frame 108 at 1.800 seconds, counting from zero. Place the main action in frames 95–107, approximately 1.583–1.783 seconds, and return to the cover composition at frame 108. The successful sample began its lead-in around frame 92. Third-party testing measured a roughly 13-frame window on iOS 26. Verify playback separately for each device and piece of media.

## Packaging

Run the script on Linux with Python 3.11 or later, `ffmpeg` built with `libx265`, `ffprobe`, `libheif.so.1`, and ImageMagick 7 with HEIC decoding enabled. Prepare a video at least two seconds long with a display aspect ratio matching the target. The script packages the first two seconds and uses even output dimensions.

For an optional transparent overlay, supply exactly 120 consecutive alpha PNG frames through an FFmpeg image-sequence pattern. Use the output width and place the overlay at a pixel `y` where its full height fits inside the canvas.

```sh
python3 scripts/make_wallpaper.py input.mov Wallpaper_PVT.zip
python3 scripts/make_wallpaper.py input.mov Glow_PVT.zip --overlay 'frames/%03d.png' --overlay-y 1020
python3 scripts/make_wallpaper.py inner.mov Inner_PVT.zip --width 2670 --height 1878
```

The MOV uses HEVC Main 8-bit, an `hvc1` tag, and a 1/600 time base. The HEIC uses the independently decodable video sample at 1.800 seconds. The cover and MOV share a new UUID. Validation checks the full video decode, HEIC decode and EXIF, matching content ID, `live-photo-info` and still-image-time tracks, two `cdsc` video track references, marker timing, and ZIP integrity.

Review frames 95, 99, 103, and 108 for visible movement, the final held composition, and text legibility. Test Photos playback, Lock Screen wake playback, and ordinary MOV looping as separate outcomes.

- [Apple iPhone Duo technical specifications](https://www.apple.com/iphone-duo/specs/)
- [Apple Live Photo Lock Screen instructions](https://support.apple.com/en-us/120734)
- [Third-party wake-window measurements](https://lockimate.com/guides/how-long-live-wallpaper-plays-iphone/)
- [Timed metadata structure used by the packager](https://github.com/pudding0503/live-photo-batch/blob/main/RULES.md)
