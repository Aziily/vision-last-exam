#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p frames extra
for seq in motion audit; do
  node prepare.mjs "$seq.json"
  blender -b --factory-startup --python-exit-code 1 -P blender/build.py -- --output "$seq.blend"
  cp .tmp/blender/events.json "$seq.events.json"
  cp .tmp/blender/performance.wav "$seq.wav"
  if [ "$seq" = motion ]; then
    OUT=frames SPP=2 BEGIN=0 END=379 blender -b motion.blend --python-exit-code 1 -P render.py
  else
    OUT=extra SPP=2 BEGIN=13 END=91 blender -b audit.blend --python-exit-code 1 -P render.py
  fi
done
ffmpeg -loglevel error -y -framerate 30 -start_number 0 -i frames/f%04d.png -framerate 30 -start_number 13 -i extra/f%04d.png -i motion.wav -i audit.wav -filter_complex '[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a]apad,atrim=end_sample=608000[a];[3:a]apad,atrim=start_sample=20800:end_sample=147200,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1[out]' -map '[v]' -map '[out]' -map_metadata -1 -c:v libx264 -pix_fmt yuv420p -crf 15 -c:a aac -b:a 224k -movflags faststart output.mp4
