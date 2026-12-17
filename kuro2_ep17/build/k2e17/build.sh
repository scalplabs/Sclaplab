cd "$(dirname "$0")"
cat _s_top.txt _mid_all.txt _s_body.txt _h3.txt > _shots17.part
cat _common17.js _stage17.js _ui.part > _body17.part
cat _head17.part _helpers.part _infra.part _body17.part _util10.part _shots17.part > scene.html
sed 's#</style></head>#\#sub,\#labs{display:none!important}</style></head>#' scene.html > scene_nosub.html
