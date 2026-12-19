# start the local file server for the big Yeouido GLBs (page.route chokes on 100 MB bodies)
cd "$(dirname "$0")/.." && (curl -s -o /dev/null --noproxy "*" http://127.0.0.1:8765/ || (nohup python3 -m http.server 8765 --bind 127.0.0.1 >/dev/null 2>&1 &)); sleep 1
