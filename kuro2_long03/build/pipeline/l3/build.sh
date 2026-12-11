#!/bin/bash
cd "$(dirname "$0")" && cat _head.part _helpers.part _infra.part _tv.part _body6base.part _scale.part _util.part _bodyL3.part _richL3.part _shotsL3.part > scene.html && echo built $(wc -c < scene.html)
