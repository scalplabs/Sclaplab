"""Render a preview of an exported GLB (re-imported, so this is exactly what three.js gets).
usage: python3 preview.py name [name ...]      -> kuro-assets/preview/<name>.jpg
       python3 preview.py --sheet a b c d       -> one contact sheet image (2x2 / 3x3)
"""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit

PV = os.path.join(kit.ROOT, 'preview'); os.makedirs(PV, exist_ok=True)

def setup_world(strength=.6):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    sky = w.node_tree.nodes.new('ShaderNodeTexSky') if False else None
    bg.inputs['Color'].default_value = (.55, .58, .62, 1); bg.inputs['Strength'].default_value = strength

def light(name, loc, energy, size=1.5, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc
    d = Vector((0, 0, 0)) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o

PREVIEW_VIEW = {'ka_laser_pointer': (-25, 40), 'ka_dog_bed': (-25, 35), 'ka_chew_toys': (-25, 35), 'ka_breadboard': (-25, 40), 'ka_prism': (-20, 25), 'ka_harmonica': (-25, 35), 'ka_kalimba': (-25, 40), 'ka_ocarina': (-25, 30), 'ka_pager': (-25, 35), 'ka_floppy_disks': (-25, 40), 'ka_ddakji': (-25, 30), 'ka_gonggi': (-25, 40), 'ka_marbles': (-25, 35), 'ka_cassette_pencil': (-25, 40), 'ka_hot_tub': (-30, 30), 'ka_floor_mats': (-30, 35), 'ka_bucket_door': (30, 15), 'ka_retro_computer': (-25, 15), 'ka_flip_phone': (-25, 35), 'ka_jukebox': (-25, 8), 'ka_pinball': (-30, 25), 'ka_cash_register': (-25, 18), 'ka_newspaper_stack': (-25, 40), 'ka_whiskey_decanter': (-25, 18), 'ka_receipt_printer': (-30, 15), 'ka_handheld_console': (-20, 20), 'ka_vintage_mic': (-25, 8), 'ka_exec_desk_set': (-20, 30), 'ka_shopping_bags': (-25, 15), 'ka_steak_dinner': (-25, 40), 'ka_ramen_bowl': (-20, 40), 'ka_ice_cream_cone': (-20, 10), 'ka_club_sandwich': (-25, 30), 'ka_salad_bowl': (-20, 45), 'ka_fruit_tart': (-20, 35), 'ka_cocktail_set': (-25, 20), 'ka_watermelon': (-25, 35), 'ka_cheese_board': (-20, 45), 'ka_hotdog': (-30, 35), 'ka_jjajangmyeon': (-20, 45), 'ka_pancake_stack': (-25, 25), 'ka_chesterfield_sofa': (-30, 15), 'ka_vanity_dresser': (-25, 15), 'ka_rocking_chair': (-35, 15), 'ka_egg_chair': (-30, 12), 'ka_home_aquarium': (-20, 12), 'ka_coat_rack': (-30, 10), 'ka_baby_crib': (-30, 25), 'ka_bunk_bed': (-35, 15), 'ka_hammock': (-30, 20), 'ka_arc_lamp': (-60, 10), 'ka_tv_console': (-20, 10), 'ka_supercar': (-35, 12), 'ka_baby_stroller': (-40, 15), 'ka_motor_yacht': (-40, 15), 'ka_jet_ski': (-40, 18), 'ka_private_jet': (-35, 18), 'ka_golf_cart': (-35, 15), 'ka_camper_van': (-35, 12), 'ka_food_truck': (55, 12), 'ka_tractor': (-35, 12), 'ka_go_kart': (-35, 22), 'ka_ambulance': (-35, 12), 'ka_e_bike': (-70, 10), 'ka_rose_bouquet': (-20, 15), 'ka_graduation_set': (-25, 35), 'ka_massage_chair': (-40, 15), 'ka_gas_burner': (-25, 30), 'ka_delivery_bag': (-25, 30), 'ka_soda_pack': (-25, 25), 'ka_breakfast_plate': (-20, 50), 'ka_card_terminal': (-30, 25), 'ka_steam_iron': (-40, 25), 'ka_photo_frames': (-10, 12), 'ka_pet_corner': (-25, 35), 'ka_toolbox_set': (-25, 35), 'ka_knife_block': (-35, 15), 'ka_golf_bag': (-35, 12), 'ka_baseball_set': (-25, 40), 'ka_tennis_set': (-20, 45), 'ka_fishing_rod': (-75, 12), 'ka_surfboard': (-40, 30), 'ka_fire_axe_case': (-25, 8), 'ka_katana_stand': (-15, 15), 'ka_snow_globe': (-20, 15), 'ka_vault_door': (-30, 10), 'ka_cash_case': (-25, 40), 'ka_dartboard': (-20, 8), 'ka_passport_set': (-20, 50), 'ka_dessert_tower': (-25, 20), 'ka_patbingsu': (-25, 30), 'ka_cosmetics_set': (-25, 30), 'ka_tablet_stylus': (-20, 40), 'ka_smartwatch': (-30, 25), 'ka_yoga_mat': (-40, 30), 'ka_rotary_phone': (-30, 28), 'ka_sport_motorcycle': (-60, 15), 'ka_sushi_platter': (-25, 40), 'ka_lounge_chair': (-35, 18), 'ka_sunglasses': (-25, 25), 'ka_sneakers_pair': (-55, 22), 'ka_car_key_fob': (-30, 35), 'ka_gaming_pc': (-35, 15), 'ka_ocean_wave': (70, 14), 'ka_bowling': (25, 30), 'ka_swimming_pool': (30, 40), 'ka_scoreboard': (15, 10), 'ka_jack_o_lantern': (10, 12), 'ka_tarot_spread': (20, 45), 'ka_taegeuk_fan': (0, 10), 'ka_hahoe_mask': (20, 8), 'ka_turtle_ship': (35, 25), 'ka_tower_crane': (-35, 15), 'ka_construction_site': (-25, 20), 'ka_microscope': (-35, 15), 'ka_lab_glassware': (-20, 25), 'ka_newtons_cradle': (-20, 15), 'ka_cell_cutaway': (70, 30), 'ka_neuron': (-10, 10), 'ka_molecule_caffeine': (-10, 10), 'ka_baduk': (-25, 40), 'ka_yut': (-20, 45), 'ka_house_of_cards': (-15, 10), 'ka_roulette': (-25, 40), 'ka_jenga': (-25, 15), 'ka_ping_pong': (-35, 30), 'ka_basketball_hoop': (-50, 10), 'ka_ocean_tile': (-20, 20), 'ka_waterfall': (-25, 12), 'ka_fountain': (-30, 22), 'ka_iceberg': (-20, 4), 'ka_whirlpool': (-20, 40), 'ka_beach': (-25, 30), 'ka_cliff_edge': (-40, 12), 'ka_pier': (-35, 25), 'ka_galaxy': (-20, 35), 'ka_black_hole': (-20, 14), 'ka_moon_surface': (-30, 30), 'ka_star_dome': (-25, 25), 'ka_meteor_shower': (-10, 5), 'ka_telescope': (-60, 12), 'ka_hand_r': (-8, 8), 'ka_hand_l': (-8, 8), 'ka_glove_r': (-8, 8), 'ka_hand_phone': (-15, 10), 'ka_hands_clap': (-10, 8), 'ka_handshake': (-15, 12), 'ka_hand_pen': (-30, 40), 'ka_hand_mouse': (-30, 35), 'ka_hand_coin': (-25, 15), 'ka_alley_set': (-70, 28), 'ka_shop_chicken': (-28, 12), 'ka_shop_pharmacy': (-28, 12), 'ka_shop_bunsik': (-28, 12), 'ka_shop_pcbang': (-28, 12), 'ka_shop_bakery': (-28, 12), 'ka_shop_hair': (-28, 12), 'ka_shop_realestate': (-28, 12), 'ka_shop_laundry': (-28, 12), 'ka_shop_hof': (-28, 12), 'ka_shop_academy': (-28, 12), 'ka_shop_vacant': (-28, 12), 'ka_tr_page_flip': (-30, 35), 'ka_tr_iris': (-10, 6), 'ka_tr_countdown': (-10, 6), 'ka_tr_paper_tear': (-15, 8), 'ka_tr_stage_curtain': (-15, 10), 'ka_penrose_stairs': (-35, 35), 'ka_mirror_hall': (-20, 30), 'ka_endless_corridor': (-15, 12), 'ka_void_chair': (-30, 20), 'ka_scriptorium': (-30, 28), 'ka_sundial': (-30, 40), 'ka_seowon_maru': (-30, 18), 'ka_desk_clutter': (-30, 32), 'ka_entrance_shoes': (-30, 35), 'ka_cable_mess': (-30, 45), 'ka_laundry_pile': (-30, 30), 'ka_paper_piles': (-30, 35), 'ka_cork_board': (-20, 12), 'ka_frog_well': (-25, 48), 'ka_butterfly': (-30, 35), 'ka_snake': (-30, 40), 'ka_room_gallery': (-25, 25), 'ka_room_courtroom': (-25, 30), 'ka_room_prison_cell': (-20, 25), 'ka_room_library': (-25, 25), 'ka_room_bathroom': (-25, 32), 'ka_room_lecture_hall': (-20, 30), 'ka_city_tower': (-25, 8), 'ka_palace_gate': (-25, 12), 'ka_river_bridge': (-25, 14), 'ka_ferris_wheel': (-20, 8), 'ka_airliner': (-40, 20), 'ka_bullet_train': (-35, 14), 'ka_grave_set': (-25, 18), 'ka_trolley_problem': (-25, 35), 'ka_panopticon': (-30, 35), 'ka_chinese_room': (-30, 25), 'ka_sisyphus': (-10, 10), 'ka_room_conv_store': (-25, 35), 'ka_room_subway_platform': (-20, 25), 'ka_room_elevator': (-4, 10), 'ka_room_hospital': (-30, 30), 'ka_room_laundromat': (-20, 30), 'ka_fx_shockwave': (-25, 40), 'ka_fx_impact_burst': (-15, 6), 'ka_fx_speed_lines': (-15, 6), 'ka_fx_sweat_drop': (-15, 6), 'ka_fx_anger_mark': (-15, 6), 'ka_fx_sparkles': (-15, 6), 'ka_fx_confetti_burst': (-15, 6), 'ka_fx_smoke_poof': (-15, 6), 'ka_fx_heart_burst': (-15, 6), 'ka_fx_zzz': (-15, 6), 'ka_fx_dizzy_stars': (-15, 6), 'ka_fx_scribble': (-15, 6), 'ka_fx_speech_bubble': (-15, 6), 'ka_fx_thought_bubble': (-15, 6), 'ka_fx_tear_streams': (-15, 6), 'ka_fx_gloom_lines': (-15, 6), 'ka_fx_soul_ghost': (-15, 6), 'ka_room_bedroom': (28, 32), 'ka_room_gosiwon': (25, 38), 'ka_room_noraebang': (-20, 30), 'ka_room_reading_hall': (-25, 35), 'ka_room_pcbang': (-25, 35), 'ka_skyline_day': (-15, 8), 'ka_skyline_night': (-15, 8), 'ka_backdrop_mountains': (-10, 14), 'ka_backdrop_hills': (-10, 14), 'ka_backdrop_mesas': (-10, 12), 'ka_forest_backdrop': (-15, 12), 'ka_tile_desert': (-30, 25), 'ka_room_oneroom': (28, 32), 'ka_room_meeting': (-30, 35), 'ka_room_classroom': (-25, 35), 'ka_room_living': (-30, 32),
                'ka_cafe_interior': (-30, 32), 'ka_hallway_victorian': (-12, 30), 'ka_subway_car': (-30, 45), 'ka_stage': (-20, 12), 'ka_cyclorama': (-30, 22), 'ka_staircase': (-55, 25), 'ka_cave_plato': (-20, 25), 'ka_maze': (-30, 50), 'ka_chess_set': (-30, 40), 'ka_laurel_wreath': (-30, 60), 'ka_compass': (-30, 55)}
PREVIEW_HIDE = {'ka_subway_car': ('roof', 'ceiling_lights')}
PREVIEW_T = {'ka_dishwasher': 1.5, 'ka_kimchi_fridge': 1.5, 'ka_waffle_maker': 1.6, 'ka_popcorn_cart': .5, 'ka_cotton_candy': 1.6, 'ka_soft_serve': 1.6, 'ka_dish_rack': .1, 'ka_cutting_board': .1, 'ka_auto_feeder': .6, 'ka_pet_carrier': 1.5, 'ka_litter_box': .3, 'ka_laser_pointer': .4, 'ka_chew_toys': 1.0, 'ka_scratch_post': .2, 'ka_space_helmet': 0, 'ka_radar_dish': 1.0, 'ka_mars_habitat': 1.5, 'ka_cubesat': 2.0, 'ka_moon_flag': .3, 'ka_space_food': 1.0, 'ka_tesla_coil': .05, 'ka_lava_lamp': 1.0, 'ka_drinking_bird': 1.0, 'ka_pendulum_wave': 1.3, 'ka_dino_skull': .6, 'ka_trebuchet': .2, 'ka_breadboard': .1, 'ka_bunsen_flask': .5, 'ka_test_tubes': .7, 'ka_haegeum': .5, 'ka_kkwaenggwari': .2, 'ka_jing': .3, 'ka_sogo': .3, 'ka_bagpipe': 1.0, 'ka_marimba': .125, 'ka_pager': .5, 'ka_vcr': .8, 'ka_pet_egg': .2, 'ka_ddakji': .2, 'ka_gonggi': .5, 'ka_marbles': .4, 'ka_jegi': .3, 'ka_spinning_top': .4, 'ka_yoyo': .45, 'ka_yeontan_stove': 1.0, 'ka_cassette_pencil': .3, 'ka_sled': 1.0, 'ka_picnic_set': 1.5, 'ka_marshmallow_roast': .5, 'ka_rain_boots': .3, 'ka_sandcastle': .25, 'ka_sheep_towel': 0, 'ka_sauna_eggs': 1.0, 'ka_hot_tub': 1.5, 'ka_kiln_dome': 0, 'ka_locker_key': .2, 'ka_shoe_lockers': 1.5, 'ka_snack_cooler': 1.5, 'ka_egg_crack': .8, 'ka_scrub_mitt': .3, 'ka_banana_peel': .0, 'ka_rubber_chicken': .0, 'ka_whoopee_cushion': .5, 'ka_cream_pie': 1.0, 'ka_anvil': .65, 'ka_toy_hammer': .6, 'ka_glove_box': 1.2, 'ka_snake_can': 1.2, 'ka_magnet': 1.8, 'ka_bucket_door': .6, 'ka_mouse_trap': .3, 'ka_rake_gag': .55, 'ka_uv_lamp': .75, 'ka_polygraph': 1.2, 'ka_police_badge': 2.0, 'ka_stakeout_kit': 2.0, 'ka_judge_gavel': .25, 'ka_badminton_set': .15, 'ka_archery_target': .8, 'ka_rowing_machine': .6, 'ka_jump_rope': .45, 'ka_kayak': .4, 'ka_advent_wreath': 3.0, 'ka_valentine_box': 1.5, 'ka_party_popper': 1.0, 'ka_pinata': .6, 'ka_party_blower': .8, 'ka_wheelbarrow': .5, 'ka_welding_station': 1.0, 'ka_car_dashboard': .6, 'ka_fuel_pump': 2.0, 'ka_tire_change': 2.0, 'ka_road_barrier': .3, 'ka_jackhammer': .5, 'ka_mandu_steamer': 2.0, 'ka_galbi_grill': 1.0, 'ka_budae_jjigae': .5, 'ka_odeng_pot': 1.0, 'ka_ufo': 1.5, 'ka_humanoid_robot': 1.0, 'ka_time_machine': 1.5, 'ka_sword_in_stone': 2.5, 'ka_dragon_egg': 2.0, 'ka_little_alien': .8, 'ka_cartoon_bomb': 1.0, 'ka_magic_lamp': 2.0, 'ka_magic_portal': .5, 'ka_flashlight': 1.0, 'ka_selfie_stick': 1.5, 'ka_flip_lighter': 1.0, 'ka_hd_dosirak': 1.5, 'ka_clipboard': 1.6, 'ka_paper_airplane': 0.0, 'ka_sport_bottle': 1.0, 'ka_sparkler': .5, 'ka_id_lanyard': .3, 'ka_key_ring': .4, 'ka_hd_cow': .5, 'ka_hd_pig': .2, 'ka_hd_sheep': .4, 'ka_hd_goat': .3, 'ka_hd_deer': .4, 'ka_hd_fox': .22, 'ka_hd_bear': .5, 'ka_hd_lion': .4, 'ka_hd_elephant': .6, 'ka_hd_panda': .6, 'ka_hd_hen': .0, 'ka_hd_duck': .3, 'ka_hd_shiba': .25, 'ka_hd_corgi': .15, 'ka_hd_cat': .3, 'ka_hd_horse': .4, 'ka_hd_rabbit': .45, 'ka_hd_parrot': .7, 'ka_hd_pigeon': .2, 'ka_hd_owl': 0.0, 'ka_hd_hamster': .1, 'ka_hd_goldfish': 1.0, 'ka_hd_tortoise': 1.0, 'ka_hd_penguin': .25, 'ka_accordion': .5, 'ka_synthesizer': 1.3, 'ka_mixing_console': 1.0, 'ka_music_stand': .75, 'ka_moving_head': 1.0, 'ka_trumpet': .3, 'ka_cello': .5, 'ka_funeral_altar': 1.0, 'ka_money_counter': .8, 'ka_handcuffs': 1.0, 'ka_shattering_vase': .75, 'ka_water_throw': .75, 'ka_kimchi_slap': .85, 'ka_money_envelope': 1.5, 'ka_dna_result': 1.5, 'ka_pregnancy_test': 3.0, 'ka_barber_chair': 2.5, 'ka_nail_station': 1.0, 'ka_fitting_room': 1.6, 'ka_checkout_counter': .95, 'ka_lipstick_display': 2.0, 'ka_gift_wrap': 1.0, 'ka_clothing_rack': .5, 'ka_school_lockers': 2.0, 'ka_class_blackboard': 3.0, 'ka_anatomy_skeleton': 1.0, 'ka_lab_bench': .4, 'ka_pencil_case': 1.6, 'ka_study_cubicle': 1.0, 'ka_art_easel': 1.0, 'ka_school_bus': 2.5, 'ka_upright_piano': 1.0, 'ka_sewing_machine': .6, 'ka_calligraphy_set': 4.0, 'ka_tteok_mortar': .8, 'ka_hotteok_griddle': 1.0, 'ka_bungeoppang_stall': .45, 'ka_retro_computer': 2.0, 'ka_flip_phone': 1.6, 'ka_jukebox': .3, 'ka_cash_register': 1.0, 'ka_receipt_printer': 2.0, 'ka_whiskey_decanter': 1.5, 'ka_ramen_bowl': 1.6, 'ka_ice_cream_cone': 2.0, 'ka_pancake_stack': 1.5, 'ka_steak_dinner': .6, 'ka_vanity_dresser': 2.0, 'ka_tv_console': 1.0, 'ka_home_aquarium': 1.0, 'ka_food_truck': 2.0, 'ka_camper_van': 2.0, 'ka_private_jet': 3.0, 'ka_ambulance': .1, 'ka_delivery_bag': 2.0, 'ka_card_terminal': 1.0, 'ka_steam_iron': .7, 'ka_gas_burner': .7, 'ka_soda_pack': .9, 'ka_toolbox_set': 2.0, 'ka_fire_axe_case': 2.0, 'ka_snow_globe': 1.0, 'ka_cash_case': 2.4, 'ka_yoga_mat': 2.4, 'ka_vault_door': 6.0, 'ka_cosmetics_set': 2.0, 'ka_smartwatch': 1.0, 'ka_air_fryer': 2.0, 'ka_dartboard': 1.2, 'ka_gold_bars': 1.6, 'ka_tube_radio': 2.5, 'ka_upright_vacuum': .8, 'ka_iron_board': .8, 'ka_mop_bucket': .5, 'ka_broom_dustpan': 1.2, 'ka_kitchen_faucet': 1.5, 'ka_toothbrush_cup': .6, 'ka_hair_dryer': .3, 'ka_digital_doorlock': 1.4, 'ka_video_intercom': .5, 'ka_light_switch': 1.2, 'ka_humidifier': 1.5, 'ka_water_cooler': 1.6, 'ka_file_cabinet': 1.5, 'ka_stapler': .7, 'ka_dojang_stamp': 2.2, 'ka_calculator': 2.6, 'ka_time_clock': 1.0, 'ka_desk_phone': .1, 'ka_hole_punch': 1.5, 'ka_sticky_note_wall': 1.8, 'ka_tape_dispenser': 1.0, 'ka_mail_cart': 2, 'ka_binder_shelf': 1.4, 'ka_slide': 1.4, 'ka_photo_booth': .54, 'ka_mailbox': 1.1, 'ka_turnstile': 1.4, 'ka_sandbox': 1.2, 'ka_swing_set': .6, 'ka_retro_tv': 2, 'ka_claw_machine': 4.2, 'ka_drawing_tablet': 1.8, 'ka_office_printer': 2.5, 'ka_printer_3d': 3, 'ka_walkie_talkie': .9, 'ka_shredder': 1.3, 'ka_defibrillator': 3.02, 'ka_wheelchair': 1.5, 'ka_gurney': 1.5, 'ka_pill_bottle': 2, 'ka_medicine_cabinet': 2, 'ka_syringe': 1.0, 'ka_geyser': 1.8, 'ka_ocean_wave': 1.9, 'ka_storm_cloud': 1.3, 'ka_dandelion': .2, 'ka_puddle_ripples': 1.4, 'ka_falling_leaves': 1.5, 'ka_soap_bubbles': 1.0, 'ka_oven': 2.0, 'ka_steamer': 2.0, 'ka_frying_pan': .75, 'ka_toaster': 2.7, 'ka_wok': .55, 'ka_soccer_goal': 1.2, 'ka_boxing_bag': .9, 'ka_bowling': 2.0, 'ka_scoreboard': 1.6, 'ka_hurdles': 2, 'ka_barbell': 3, 'ka_trampoline': .58, 'ka_fireworks': 2.7, 'ka_tarot_spread': 4, 'ka_music_box': 2.5, 'ka_time_capsule': 3, 'ka_detective_board': 5, 'ka_taegeuk_fan': 1.5, 'ka_bell_pavilion': 1.4, 'ka_onggi_terrace': 1.5, 'ka_excavator': 2.2, 'ka_dump_truck': 3.0, 'ka_fire_truck': 4.0, 'ka_forklift': 2.0, 'ka_helicopter': 2.0, 'ka_garbage_truck': 2.6, 'ka_neuron': .6, 'ka_robot_arm': 1.3, 'ka_claw_machine': 2.0, 'ka_basketball_hoop': .8, 'ka_slot_machine': 3.5, 'ka_gacha': 2.5, 'ka_yut': 2.0, 'ka_baduk': 2.0, 'ka_volcano': 1.0, 'ka_cliff_edge': .9, 'ka_meteor_shower': 1.4, 'ka_tr_stage_curtain': .7, 'ka_tr_page_flip': .8, 'ka_tr_iris': .55, 'ka_tr_roller_shutter': 1.4, 'ka_tr_paper_tear': .45, 'ka_tr_countdown': .5, 'ka_tr_folding_screen': 1.6, 'ka_tr_blinds': .5, 'ka_tr_card_flip': .45, 'ka_tr_hanji_doors': .7, 'ka_tr_crt_off': .25, 'ka_floating_doors': 1.6, 'ka_tightrope': 2.0, 'ka_marionette': .3, 'ka_ladder_to_sky': 3.0, 'ka_penrose_stairs': 1.0, 'ka_printing_press': 1.2, 'ka_scriptorium': .3, 'ka_cork_board': .6, 'ka_info_pie_chart': 1.4, 'ka_info_line_graph': 2.0, 'ka_info_venn': 1.4, 'ka_info_timeline': 2.0, 'ka_info_seesaw': 1.1, 'ka_info_pyramid': 1.6, 'ka_info_digits': 1.1, 'ka_info_quotes': .7, 'ka_info_versus': .6, 'ka_info_gauge': 1.6, 'ka_info_flow': .4, 'ka_room_prison_cell': 1.3, 'ka_room_library': 1.2, 'ka_room_bathroom': 1.5, 'ka_room_lecture_hall': 1.5, 'ka_bullet_train': 2.0, 'ka_airliner': 0, 'ka_sisyphus': 2.0, 'ka_trolley_problem': 2.0, 'ka_ship_of_theseus': 3.0, 'ka_schrodinger_box': 1.8, 'ka_chinese_room': 1.2, 'ka_owl_minerva': 0, 'ka_record_player': 1.2, 'ka_earbuds_case': 1.1, 'ka_wallet': 1.1, 'ka_dslr_camera': .4, 'ka_room_subway_platform': 2.5, 'ka_room_elevator': 2.0, 'ka_room_hospital': 2.0, 'ka_room_laundromat': .3, 'ka_fx_impact_burst': .32, 'ka_fx_confetti_burst': .3, 'ka_fx_shockwave': .3, 'ka_fx_smoke_poof': .3, 'ka_fx_heart_burst': .7, 'ka_fx_zzz': .9, 'ka_fx_speech_bubble': .4, 'ka_fx_thought_bubble': .4, 'ka_fx_tear_streams': .35, 'ka_fx_soul_ghost': .5, 'ka_pizza_box': 1.0, 'ka_rocket': .9, 'ka_target_arrow': 2.0, 'ka_sprout_growth': 4.0, 'ka_domino_row': 1.3, 'ka_treasure_chest': 1.2, 'ka_puzzle_cube': .55, 'ka_rice_cooker': 1.0, 'ka_wall_calendar': .7, 'ka_ped_signal': 7.0, 'ka_traffic_light': 1.0, 'ka_lightning_bolt': .6, 'ka_laptop': 1.0, 'ka_cardboard_box': 1.4, 'ka_arrow_up': 1.2, 'ka_arrow_down': 1.2, 'ka_bar_chart': 2.0, 'ka_piggy_bank': .5, 'ka_window_curtains': 1.6, 'ka_scroll': 1.5, 'ka_light_bulb': 1.0, 'ka_dice': 1.2}
def render(name, out=None, res=900, samples=48, az=-35, el=18, show_ruler=True, t=None):
    kit.reset()
    bpy.ops.import_scene.gltf(filepath=os.path.join(kit.GLB, name + '.glb'))
    t = PREVIEW_T.get(name, .6 if name.startswith('ka_icon_') else 0.0) if t is None else t
    act = os.environ.get('PREVIEW_ACTION')
    if act and act in bpy.data.actions:
        for o in bpy.context.scene.objects:
            if o.type == 'ARMATURE' and o.animation_data:
                for tr in list(o.animation_data.nla_tracks): o.animation_data.nla_tracks.remove(tr)
                o.animation_data.action = bpy.data.actions[act]
    az, el = PREVIEW_VIEW.get(name, (az, el))
    bpy.context.scene.render.fps = 30
    bpy.context.scene.frame_set(int(round(t * 30)))
    [bpy.data.objects.remove(o) for o in list(bpy.context.scene.objects) if o.name.startswith('Icosphere') or o.name in PREVIEW_HIDE.get(name, ())]
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    mn = Vector((1e9,) * 3); mx = -mn
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for o in obs:
        if any(m.type == 'ARMATURE' for m in o.modifiers):
            me = o.evaluated_get(dg).to_mesh()
            pts = [o.matrix_world @ v.co for v in me.vertices]; o.evaluated_get(dg).to_mesh_clear()
        else:
            pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        for w in pts: mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    ctr = (mn + mx) / 2; size = (mx - mn).length
    # floor
    bpy.ops.mesh.primitive_plane_add(size=max(size * 8, 4), location=(ctr.x, ctr.y, mn.z))
    fl = bpy.context.object; fm = bpy.data.materials.new('floor'); fm.use_nodes = True
    fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.36, .37, .39, 1)
    fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .6
    fl.data.materials.append(fm)
    setup_world(.5)
    s = size
    light('key', (ctr.x - s * 1.2, ctr.y - s * 1.6, ctr.z + s * 1.6), 120 * s * s, s * 1.2, (1, .95, .88))
    light('fill', (ctr.x + s * 1.8, ctr.y - s * 1.0, ctr.z + s * .6), 40 * s * s, s * 1.5, (.85, .9, 1))
    light('rim', (ctr.x + s * .5, ctr.y + s * 2.0, ctr.z + s * 1.4), 90 * s * s, s * 1.0)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam)
    cam.data.lens = 70
    a = math.radians(az); e = math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    fov = 2 * math.atan(18 / cam.data.lens)
    dist = (size * .55) / math.tan(fov / 2) * 1.05
    cam.location = ctr + d * dist
    cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.clip_start = .01; cam.data.clip_end = 1000
    eye = bpy.data.objects.get('pov_eye')
    pov = eye is not None
    if pov:   # first-person kit: shoot from the eye node, 9:16, looking +Y and a little down
        cam.location = eye.matrix_world.translation; cam.rotation_euler = (math.pi / 2 - .32, 0, 0); cam.data.lens = 20
        fl.hide_render = True
    sc = bpy.context.scene; sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x = int(res * .5625) if pov else res; sc.render.resolution_y = res
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
    sc.render.filepath = out or os.path.join(PV, name + '.jpg')
    bpy.ops.render.render(write_still=True)
    return sc.render.filepath

def sheet(names, out, cell=460):
    from PIL import Image, ImageDraw
    k = math.ceil(math.sqrt(len(names)))
    rows = math.ceil(len(names) / k)
    im = Image.new('RGB', (k * cell, rows * cell), (20, 20, 22))
    dr = ImageDraw.Draw(im)
    for i, n in enumerate(names):
        p = os.path.join(PV, n + '.jpg')
        t = Image.open(p); t.thumbnail((cell, cell))
        im.paste(t, ((i % k) * cell + (cell - t.width) // 2, (i // k) * cell + (cell - t.height) // 2))
        dr.text(((i % k) * cell + 8, (i // k) * cell + 6), n, fill=(255, 255, 255))
    im.save(out, quality=85)

if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if args and args[0] == '--sheet':
        sheet(args[2:], args[1])
    else:
        for n in args:
            render(n)
