LIPS = {'mouth/mouth-lowerlip-volume-decr': .5, 'mouth/mouth-upperlip-volume-decr': .4, 'mouth/mouth-lowerlip-height-decr': .4, 'mouth/mouth-upperlip-height-decr': .3}
KR = (('asian', .75), ('caucasian', .25))
CAST = {
 'suit': dict(macro=dict(height=.58, muscle=.58, weight=.42, race=KR), face={**LIPS, 'chin/chin-width-incr': .25, 'cheek/cheek-volume-decr': .4, 'chin/chin-prominent-incr': .3, 'nose/nose-point-width-decr': .2, 'torso/torso-scale-horiz-decr': .18},
              outfit='male_elegantsuit01', shoes='shoes03', skin='skin_young_asian_male', brow='eyebrow012', lash='eyelashes01', hair={}, cloth='wool', tint=(.95, 1.02, 1.22), gain=1.15),
}
