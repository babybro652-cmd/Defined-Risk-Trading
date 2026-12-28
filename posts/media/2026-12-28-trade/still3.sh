#!/bin/bash
# 12/28 trade 3 screenshot -> 8 s 30 fps still clip (1080x2340), extra blurs for the indicator's own
# Entry/SL/STOP labels and the bar countdown. cut.py then crops the status bar/time axis and blurs both panels.
D=/home/user/Defined-Risk-Trading/posts/media/2026-12-28-trade
ffmpeg -loglevel error -y -loop 1 -t 8 -i $D/src/Screenshot_20261228_104532_TradingView.jpg -filter_complex \
"[0]split=5[a][b][c][d][e];[b]crop=220:62:448:638,gblur=sigma=14:steps=3[b1];[c]crop=230:90:410:902,gblur=sigma=14:steps=3[c1];[d]crop=160:50:912:1283,gblur=sigma=14:steps=3[d1];[e]crop=930:12:0:928,gblur=sigma=4[e1];\
[a][b1]overlay=448:638[x1];[x1][c1]overlay=410:902[x2];[x2][d1]overlay=912:1283[x3];[x3][e1]overlay=0:928,fps=30,format=yuv420p" \
-r 30 -c:v libx264 -crf 16 $D/src/still3.mp4
