cd "$(dirname "$0")"
cat _common16.js _stage16.js _ui.part > _body16.part
cat _head16.part _helpers.part _infra.part _body16.part _util10.part _shots16.part > scene.html
sed 's#</style></head>#\#sub,\#labs{display:none!important}</style></head>#' scene.html > scene_nosub.html
