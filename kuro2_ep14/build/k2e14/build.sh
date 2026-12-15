cd "$(dirname "$0")"
cat _common14.js _stage14.js _ui.part > _body14.part
cat _head14.part _helpers.part _infra.part _body14.part _util10.part _shots14.part > scene.html
sed 's#</style></head>#\#sub,\#labs{display:none!important}</style></head>#' scene.html > scene_nosub.html
