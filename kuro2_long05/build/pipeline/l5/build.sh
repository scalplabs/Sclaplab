#!/bin/bash
cd "$(dirname "$0")" && cat _head.part _helpers.part _infra.part _util.part _core5.part _kit5.part _kit5b.part _kit5c.part $(ls _sets5_*.part) _shots5.part $(ls _shots5_*.part 2>/dev/null) _tail5.part > scene.html && echo built $(wc -c < scene.html)
