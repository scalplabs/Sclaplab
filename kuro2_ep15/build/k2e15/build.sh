cd "$(dirname "$0")"
cat _common15.js _stage15.js _ui.part > _body15.part
cat _head15.part _helpers.part _infra.part _body15.part _util10.part _shots15.part > scene.html
sed 's#</style></head>#\#sub,\#labs{display:none!important}</style></head>#' scene.html > scene_nosub.html
