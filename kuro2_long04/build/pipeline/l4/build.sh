#!/bin/bash
cd "$(dirname "$0")" && cat _head.part _helpers.part _infra.part _people.part _util.part _sets4.part _news.part _shots4.part > ${1:-scene}.html && echo built $(wc -c < ${1:-scene}.html)
