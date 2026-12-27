#!/bin/bash
cd "$(dirname "$0")" && cat _head.part _helpers.part _infra.part _util.part _core5.part _sets5_h.part _shots5.part > scene.html && echo built $(wc -c < scene.html)
