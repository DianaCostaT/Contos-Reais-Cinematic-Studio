# V6: headless production

This version adds a tested Linux EGL OpenGL 3.3 renderer, procedural geometry, GLB mesh import with node transforms and vertex colors, independent shots, animated water and an eight-step volumetric cloud approximation, rigid-segment humanoid joints, and a complete FFmpeg composition path. The current render uses an independent integrated shader rather than requiring the previous V5.1 snippets. Coordinates: Y-up, +Z forward. The earlier Blender backend is unchanged.

## Run inside the chat execution environment

Preflight: confirm libEGL.so.1, libGL.so.1, numpy, trimesh, FFmpeg (with libass), and FFprobe. The example uses local files only. Run python tools/build_episode.py PRIVATE_MANIFEST.json OUTPUT.mp4 --work PRIVATE_WORKDIR. A manifest contains width, height, fps, narration, optional music, shots (scene: aircraft/ship/human/demo, duration in seconds, optional environment and model path), and captions (start, end, text). Paths are relative to the manifest. Use an even exact 9:16 render size. Shot durations must match the narration. Independent rendered shots are cached by scene inputs, model file and code hash; work directory must be private. If using a multi-file glTF, hash all dependency files manually or clear the cache before changes. A single GLB is preferable.

## Verified in chat runtime, 2026-12-07

9.0 seconds; 216 frames, 24 FPS, 432x768 native, H.264 and AAC, full decode successful. Three independent shots: local GLB aircraft, procedural ship, procedural articulated person in forest. Synthesized Portuguese diagnostic voice, local music and manually timed ASS captions. Mesa llvmpipe CPU renderer. No photographs. Not a finished channel episode.

## Limitations

Professional external model downloads were blocked by network DNS; use licensed local GLB models when supplied. Import supports static geometry and vertex colors (texture conversion to vertex colors where possible), not full texture PBR or glTF skeletal animation. The humanoid uses hierarchical rigid parts, not a skinned character. The ship, landscapes and clouds are simplified. Ocean and forest were rendered in the test; city, desert and mountain presets have not been independently visually tested. Camera paths are scene-specific; no generic scene editor or collision simulation yet. ASR adapter tools/transcribe.py is optional and untested because no faster-whisper or offline model is installed. Use actual word timestamps where available or transparently label manually estimated timings. No claim of native Full HD performance, global illumination or photorealism. Full episodes still require episode-specific scene direction and runtime time budget. Do not publish the diagnostic audio, video, private GLB or other unpublished media in this public repository.
