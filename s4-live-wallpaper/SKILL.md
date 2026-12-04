---
name: s4-live-wallpaper
description: Make iPhone Live Photos and animated Lock Screen wallpapers from a prompt, reference, still image, or short video. Covers composition, wake motion, matched HEIC covers, PVT packaging, and import troubleshooting. Use for iPhone Duo outer or inner display wallpapers, image or video to Live Photo conversion, stronger wake animation, or Motion Not Available and missing wallpaper items.
---

# S4 Live Wallpaper

## Language

Use the conversation language the user explicitly requests. Otherwise, infer it from their request and the surrounding conversation. Use it for questions, progress, delivery, and troubleshooting. Preserve artwork lettering and any exact device error text the user provides.

## Prepare the wallpaper

1. Determine the requested phone, display, orientation, and deliverable from the current request. Use the selected source and style. If the display is ambiguous and the choice affects the output, ask which display to target. For other devices, verify the display dimensions before exporting.
2. Follow the [Lock Screen specification](references/lock-screen.md) for dimensions, safe areas, and motion timing. Crop proportionally or recompose the scene, and use an actual Lock Screen screenshot when available. Preserve the user's lettering, logo placement, sizing, and spacing corrections.
3. Use ImageGen when the user requests image creation or semantic image edits and the tool is available. If the user wants to choose a still first, deliver a clean static preview and wait for selection before animating it.
4. Build motion to suit the scene. For a still, use an appropriate layered effect such as a traveling light beam, lightning, drifting particles, or moving layers. If the user specifies Seedance, use the available Seedance workflow. Concentrate visible action before the key frame and settle back at the key frame. Design a separate seam if the user also requests a looping MOV.

## Package and verify

1. Run [the packager](scripts/make_wallpaper.py) in Linux with the required dependencies. Provide a prepared clip at least two seconds long, cropped to the target display aspect ratio. Use a new output filename for each test so the iPhone can import it as a new item.
2. The packager creates a two-second HEVC MOV, an HEIC cover from the same key frame, matching content IDs, two timed metadata tracks, and a ZIP containing the complete `.pvt` bundle.
3. Review the decoded cover and frames before, during, and after the wake window. Confirm output dimensions, motion visibility, return to the intended pose, and lettering legibility. Report file validation and on-device Lock Screen playback separately. If packaging or validation fails, report the specific failure and offer any valid deliverable the user requested.
4. Deliver the complete ZIP and the steps below. Label any standalone still or preview MOV separately.

## Import and test on iPhone

1. On a Mac, extract the ZIP and drag the entire `.pvt` package into Photos. Verify that Photos shows one item marked **LIVE**, then sync it to the iPhone. If the file is on the iPhone, AirDrop the complete ZIP to the Mac or download it using the same account.
2. On the iPhone, open the imported item in **Photos**, then choose **Share → Use as Wallpaper** and turn on Live Photo motion. Lock and wake the screen to test it. This route worked on the user's Duo outer display even when the wallpaper picker did not list the imported item.
3. If Photos plays the item on long press but the Lock Screen shows **Motion Not Available**, verify the paired IDs, cover, key-frame timing, and metadata. Rebuild with a new filename and import it as a new item. The same applies if the key photo will not save. For this workflow, use the Mac Photos import of the complete package. Separate image and video files in the iPhone Files app did not offer a working merge on the tested device.
