cd "$(dirname "$0")/.."
SCENE=l4/scene.html VW=1920 VH=1080 RANGES=${1:-0-353.56} WORKERS=4 node render5.js full l4/full > l4/render.log 2>&1; echo FIN >> l4/render.log
