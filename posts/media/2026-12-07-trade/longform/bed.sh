#!/bin/bash
# usage: bed.sh DUR OUT.m4a track1 track2 ...
DUR=$1; OUT=$2; shift 2
M=/home/user/Defined-Risk-Trading/drt/audio/music
args=(); fl=""; i=0
for t in "$@"; do args+=(-i $M/$t.mp3); fl+="[$i:a]"; i=$((i+1)); done
ffmpeg -loglevel error -y "${args[@]}" -filter_complex "${fl}concat=n=$i:v=0:a=1,aresample=48000[a]" -map "[a]" -c:a pcm_s16le pl_$OUT.wav
ffmpeg -loglevel error -y -stream_loop 3 -i pl_$OUT.wav -af "atrim=0:$DUR,afade=t=in:d=1.5,afade=t=out:st=$(python3 -c "print($DUR-4)"):d=4,loudnorm=I=-22:TP=-2:LRA=7" -ar 48000 -c:a aac -b:a 192k $OUT
ffmpeg -i $OUT -af ebur128 -f null - 2>&1 | grep -A3 "Integrated loudness" | head -3
