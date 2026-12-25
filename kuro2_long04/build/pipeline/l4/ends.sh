python3 -c "
import json;T=json.load(open('$(dirname "$0")/timeline.json'))['segments'];print(','.join(str(round(s['end']-.12,2)) for s in T))"
