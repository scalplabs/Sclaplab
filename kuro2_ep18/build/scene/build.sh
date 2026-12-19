cd "$(dirname "$0")"
cat _common17.js _base18.js _yd18.js _ui.part > _body18.part
cat _head18.part _helpers.part _infra.part _body18.part _util10.part _shots18.js > scene.html
sed 's#</style></head>#\#sub,\#labs{display:none!important}</style></head>#' scene.html > scene_nosub.html
