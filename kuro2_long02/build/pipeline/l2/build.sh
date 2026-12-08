#!/bin/bash
cd "$(dirname "$0")" && cat _head.part _helpers.part _infra.part _tv.part _body6base.part _scale.part _bodyL.part _util.part _shotsL.part > scene.html && echo built $(wc -c < scene.html)
