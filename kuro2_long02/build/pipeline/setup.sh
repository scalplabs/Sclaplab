#!/bin/bash
# 한 번만 실행: three.js(r160)와 파이썬 패키지 설치. Playwright/Chromium, ffmpeg 는 환경에 이미 있어야 함.
set -e
cd "$(dirname "$0")"
mkdir -p node && cp package.json node/package.json && (cd node && npm install --no-audit --no-fund)
pip install -q -r requirements.txt
node -e "require('playwright')" && echo "playwright OK"
ffmpeg -version | head -1
