"""Custom Albanian national focus tree ('alb_pve_focus_tree') for Concert of Powers."""

from __future__ import annotations

from pathlib import Path

ALB_FOCUS_TREE_TXT = """focus_tree = {
\tid = alb_pve_focus_tree

\tcountry = {
\t\tfactor = 0
\t\tmodifier = {
\t\t\tadd = 20
\t\t\ttag = ALB
\t\t}
\t}

\tdefault = no
\treset_on_civilwar = no

\tcontinuous_focus_position = { x = 50 y = 900 }

\t# ==========================================
\t# ROOT: DIE LAGE DER NATION
\t# ==========================================
\tfocus = {
\t\tid = ALB_pve_state_of_the_nation
\t\ticon = GFX_goal_generic_national_unity
\t\tx = 6
\t\ty = 0
\t\tcost = 5

\t\tai_will_do = { factor = 20 }

\t\tcompletion_reward = {
\t\t\tadd_political_power = 120
\t\t\tadd_stability = 0.05
\t\t\tadd_war_support = 0.05
\t\t}
\t}

\t# ==========================================
\t# WIRTSCHAFT & INFRASTRUKTUR (LINKS: x = 0..2)
\t# ==========================================
\tfocus = {
\t\tid = ALB_pve_tirana_durres_highway
\t\ticon = GFX_goal_generic_construct_infrastructure
\t\tprerequisite = { focus = ALB_pve_state_of_the_nation }
\t\tx = 1
\t\ty = 1
\t\tcost = 10

\t\tai_will_do = { factor = 15 }

\t\tcompletion_reward = {
\t\t\t44 = {
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = infrastructure
\t\t\t\t\tlevel = 1
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t\tadd_extra_state_shared_building_slots = 2
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = industrial_complex
\t\t\t\t\tlevel = 1
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t}
\t\t\t934 = {
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = infrastructure
\t\t\t\t\tlevel = 1
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t}
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_kucova_oil_fields
\t\ticon = GFX_goal_generic_oil_refinery
\t\tprerequisite = { focus = ALB_pve_tirana_durres_highway }
\t\tx = 0
\t\ty = 2
\t\tcost = 10

\t\tai_will_do = { factor = 12 }

\t\tcompletion_reward = {
\t\t\t44 = {
\t\t\t\tadd_resource = {
\t\t\t\t\ttype = oil
\t\t\t\t\tamount = 12
\t\t\t\t}
\t\t\t\tadd_extra_state_shared_building_slots = 1
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = industrial_complex
\t\t\t\t\tlevel = 1
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t}
\t\t\tadd_ideas = alb_pve_oil_boom_idea
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_chrome_bauxite_mines
\t\ticon = GFX_goal_generic_construction2
\t\tprerequisite = { focus = ALB_pve_tirana_durres_highway }
\t\tx = 2
\t\ty = 2
\t\tcost = 10

\t\tai_will_do = { factor = 12 }

\t\tcompletion_reward = {
\t\t\t934 = {
\t\t\t\tadd_resource = {
\t\t\t\t\ttype = chromium
\t\t\t\t\tamount = 12
\t\t\t\t}
\t\t\t\tadd_extra_state_shared_building_slots = 1
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = industrial_complex
\t\t\t\t\tlevel = 1
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t}
\t\t\t44 = {
\t\t\t\tadd_resource = {
\t\t\t\t\ttype = aluminium
\t\t\t\t\tamount = 10
\t\t\t\t}
\t\t\t}
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_elbasan_arms_works
\t\ticon = GFX_goal_generic_construct_mil_factory
\t\tprerequisite = { focus = ALB_pve_kucova_oil_fields }
\t\tprerequisite = { focus = ALB_pve_chrome_bauxite_mines }
\t\tx = 1
\t\ty = 3
\t\tcost = 10

\t\tai_will_do = { factor = 14 }

\t\tcompletion_reward = {
\t\t\t44 = {
\t\t\t\tadd_extra_state_shared_building_slots = 2
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = arms_factory
\t\t\t\t\tlevel = 2
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t}
\t\t\t805 = {
\t\t\t\tadd_extra_state_shared_building_slots = 1
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = arms_factory
\t\t\t\t\tlevel = 1
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t}
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_university_of_tirana
\t\ticon = GFX_focus_research
\t\tprerequisite = { focus = ALB_pve_elbasan_arms_works }
\t\tx = 1
\t\ty = 4
\t\tcost = 10

\t\tai_will_do = { factor = 20 }

\t\tcompletion_reward = {
\t\t\tadd_research_slot = 1
\t\t\tadd_ideas = alb_pve_academy_spirit
\t\t}
\t}

\t# ==========================================
\t# POLITIK & GROSSALBANIEN (MITTE: x = 3..9)
\t# ==========================================
\tfocus = {
\t\tid = ALB_pve_royal_reform
\t\ticon = GFX_goal_generic_neutrality_focus
\t\tprerequisite = { focus = ALB_pve_state_of_the_nation }
\t\tx = 6
\t\ty = 1
\t\tcost = 10

\t\tai_will_do = { factor = 18 }

\t\tcompletion_reward = {
\t\t\tadd_political_power = 100
\t\t\tadd_stability = 0.10
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_pact_with_rome
\t\ticon = GFX_goal_generic_major_alliance
\t\tprerequisite = { focus = ALB_pve_royal_reform }
\t\tmutually_exclusive = { focus = ALB_pve_independent_kingdom }
\t\tx = 5
\t\ty = 2
\t\tcost = 10

\t\tavailable = {
\t\t\tITA = { exists = yes NOT = { has_war_with = ROOT } }
\t\t}

\t\tai_will_do = { factor = 10 }

\t\tcompletion_reward = {
\t\t\tadd_popularity = { ideology = fascism popularity = 0.15 }
\t\t\t44 = {
\t\t\t\tadd_extra_state_shared_building_slots = 1
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = arms_factory
\t\t\t\t\tlevel = 1
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t}
\t\t\tadd_equipment_to_stockpile = {
\t\t\t\ttype = infantry_equipment
\t\t\t\tamount = 1000
\t\t\t\tproducer = ITA
\t\t\t}
\t\t\tdiplomatic_relation = {
\t\t\t\tcountry = ITA
\t\t\t\trelation = non_aggression_pact
\t\t\t\tactive = yes
\t\t\t}
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_independent_kingdom
\t\ticon = GFX_goal_generic_fortify_city
\t\tprerequisite = { focus = ALB_pve_royal_reform }
\t\tmutually_exclusive = { focus = ALB_pve_pact_with_rome }
\t\tx = 7
\t\ty = 2
\t\tcost = 10

\t\tai_will_do = { factor = 10 }

\t\tcompletion_reward = {
\t\t\tadd_war_support = 0.15
\t\t\tadd_ideas = alb_pve_skanderbeg_legacy
\t\t\t44 = {
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = bunker
\t\t\t\t\tlevel = 2
\t\t\t\t\tprovince = 9914
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = coastal_bunker
\t\t\t\t\tlevel = 2
\t\t\t\t\tprovince = 13255
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t}
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_albanian_irredentism
\t\ticon = GFX_goal_generic_demand_territory
\t\tprerequisite = {
\t\t\tfocus = ALB_pve_pact_with_rome
\t\t\tfocus = ALB_pve_independent_kingdom
\t\t}
\t\tx = 6
\t\ty = 3
\t\tcost = 10

\t\tai_will_do = { factor = 20 }

\t\tcompletion_reward = {
\t\t\tadd_war_support = 0.10
\t\t\tadd_state_claim = 802
\t\t\tadd_state_claim = 970
\t\t\tadd_state_claim = 1085
\t\t\tadd_state_claim = 1086
\t\t\tadd_state_claim = 1084
\t\t\tadd_state_claim = 1083
\t\t\tadd_state_claim = 1091
\t\t\tadd_state_claim = 1092
\t\t\thidden_effect = { pve_refresh_all_endonyms = yes }
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_integrate_kosovo_dibra
\t\ticon = GFX_goal_generic_territory_or_war
\t\tprerequisite = { focus = ALB_pve_albanian_irredentism }
\t\tx = 3
\t\ty = 4
\t\tcost = 10

\t\tai_will_do = { factor = 15 }

\t\tcompletion_reward = {
\t\t\tadd_state_core = 802
\t\t\tadd_state_core = 970
\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\t802 = {
\t\t\t\t\t\tNOT = { is_controlled_by = ROOT }
\t\t\t\t\t\towner = { NOT = { is_in_faction_with = ROOT } NOT = { has_war_with = ROOT } }
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\t802 = {
\t\t\t\t\towner = {
\t\t\t\t\t\tROOT = {
\t\t\t\t\t\t\tcreate_wargoal = { type = take_core_state target = PREV generator = { 802 970 } }
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t\tif = {
\t\t\t\tlimit = { 802 = { is_controlled_by = ROOT } }
\t\t\t\t802 = {
\t\t\t\t\tadd_extra_state_shared_building_slots = 1
\t\t\t\t\tadd_building_construction = { type = industrial_complex level = 1 instant_build = yes }
\t\t\t\t}
\t\t\t}
\t\t\thidden_effect = { pve_refresh_all_endonyms = yes }
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_integrate_podgorica_sandzak
\t\ticon = GFX_goal_generic_territory_or_war
\t\tprerequisite = { focus = ALB_pve_albanian_irredentism }
\t\tx = 5
\t\ty = 4
\t\tcost = 10

\t\tai_will_do = { factor = 15 }

\t\tcompletion_reward = {
\t\t\tadd_state_claim = 1085
\t\t\tadd_state_claim = 1092
\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\t1085 = {
\t\t\t\t\t\tNOT = { is_controlled_by = ROOT }
\t\t\t\t\t\towner = { NOT = { is_in_faction_with = ROOT } NOT = { has_war_with = ROOT } }
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\t1085 = {
\t\t\t\t\towner = {
\t\t\t\t\t\tROOT = {
\t\t\t\t\t\t\tcreate_wargoal = { type = take_claimed_state target = PREV generator = { 1085 1092 } }
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t\thidden_effect = { pve_refresh_all_endonyms = yes }
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_integrate_presevo_skopje
\t\ticon = GFX_goal_generic_political_pressure
\t\tprerequisite = { focus = ALB_pve_albanian_irredentism }
\t\tx = 7
\t\ty = 4
\t\tcost = 10

\t\tai_will_do = { factor = 15 }

\t\tcompletion_reward = {
\t\t\tadd_state_core = 1091
\t\t\tadd_state_claim = 1086
\t\t\tadd_state_claim = 803
\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\t1086 = {
\t\t\t\t\t\tNOT = { is_controlled_by = ROOT }
\t\t\t\t\t\towner = { NOT = { is_in_faction_with = ROOT } NOT = { has_war_with = ROOT } }
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\t1086 = {
\t\t\t\t\towner = {
\t\t\t\t\t\tROOT = {
\t\t\t\t\t\t\tcreate_wargoal = { type = take_claimed_state target = PREV generator = { 1091 1086 } }
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t\thidden_effect = { pve_refresh_all_endonyms = yes }
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_integrate_cameria_corfu
\t\ticon = GFX_goal_generic_forceful_treaty
\t\tprerequisite = { focus = ALB_pve_albanian_irredentism }
\t\tx = 9
\t\ty = 4
\t\tcost = 10

\t\tai_will_do = { factor = 15 }

\t\tcompletion_reward = {
\t\t\tadd_state_claim = 1084
\t\t\tadd_state_claim = 1083
\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\t1084 = {
\t\t\t\t\t\tNOT = { is_controlled_by = ROOT }
\t\t\t\t\t\towner = { NOT = { is_in_faction_with = ROOT } NOT = { has_war_with = ROOT } }
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\t1084 = {
\t\t\t\t\towner = {
\t\t\t\t\t\tROOT = {
\t\t\t\t\t\t\tcreate_wargoal = { type = take_claimed_state target = PREV generator = { 1084 1083 } }
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t\thidden_effect = { pve_refresh_all_endonyms = yes }
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_arbereshe_brothers
\t\ticon = GFX_goal_generic_demand_territory
\t\tprerequisite = { focus = ALB_pve_albanian_irredentism }
\t\tx = 11
\t\ty = 4
\t\tcost = 10

\t\tai_will_do = { factor = 8 }

\t\tcompletion_reward = {
\t\t\tadd_state_claim = 1093
\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\t1093 = {
\t\t\t\t\t\tNOT = { is_controlled_by = ROOT }
\t\t\t\t\t\towner = { NOT = { is_in_faction_with = ROOT } NOT = { has_war_with = ROOT } }
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\t1093 = {
\t\t\t\t\towner = {
\t\t\t\t\t\tROOT = {
\t\t\t\t\t\t\tcreate_wargoal = { type = take_claimed_state target = PREV generator = { 1093 } }
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t\thidden_effect = { pve_refresh_all_endonyms = yes }
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_crushing_bulgaria
\t\ticon = GFX_goal_generic_territory_or_war
\t\tprerequisite = { focus = ALB_pve_integrate_presevo_skopje }
\t\tx = 4
\t\ty = 5
\t\tcost = 10

\t\tai_will_do = { factor = 8 }

\t\tcompletion_reward = {
\t\t\tadd_state_claim = 106
\t\t\tadd_state_claim = 803
\t\t\tif = {
\t\t\t\tlimit = { BUL = { exists = yes NOT = { is_in_faction_with = ROOT } NOT = { has_war_with = ROOT } } }
\t\t\t\tcreate_wargoal = { type = annex_everything target = BUL }
\t\t\t}
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_illyrian_ambitions
\t\ticon = GFX_goal_generic_political_pressure
\t\tprerequisite = { focus = ALB_pve_integrate_podgorica_sandzak }
\t\tx = 6
\t\ty = 5
\t\tcost = 10

\t\tai_will_do = { factor = 10 }

\t\tcompletion_reward = {
\t\t\tadd_war_support = 0.10
\t\t\tadd_state_claim = 103
\t\t\tadd_state_claim = 104
\t\t\tadd_state_claim = 105
\t\t\tadd_state_claim = 109
\t\t\tadd_state_claim = 804
\t\t\tadd_state_claim = 853
\t\t\tif = {
\t\t\t\tlimit = {
\t\t\t\t\t104 = {
\t\t\t\t\t\tNOT = { is_controlled_by = ROOT }
\t\t\t\t\t\towner = { NOT = { is_in_faction_with = ROOT } NOT = { has_war_with = ROOT } }
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\t104 = {
\t\t\t\t\towner = {
\t\t\t\t\t\tROOT = {
\t\t\t\t\t\t\tcreate_wargoal = { type = take_claimed_state target = PREV generator = { 103 104 109 804 853 } }
\t\t\t\t\t\t}
\t\t\t\t\t}
\t\t\t\t}
\t\t\t}
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_crusade_against_turkey
\t\ticon = GFX_goal_generic_forceful_treaty
\t\tprerequisite = { focus = ALB_pve_integrate_cameria_corfu }
\t\tx = 8
\t\ty = 5
\t\tcost = 10

\t\tai_will_do = { factor = 6 }

\t\tcompletion_reward = {
\t\t\tadd_war_support = 0.10
\t\t\tarmy_experience = 50
\t\t\tadd_state_claim = 341
\t\t\tadd_state_claim = 797
\t\t\tif = {
\t\t\t\tlimit = { TUR = { exists = yes NOT = { is_in_faction_with = ROOT } NOT = { has_war_with = ROOT } } }
\t\t\t\tcreate_wargoal = { type = annex_everything target = TUR }
\t\t\t}
\t\t}
\t}

\t# ==========================================
\t# MILITAER, MARINE & LUFTWAFFE (RECHTS: x = 13..15)
\t# ==========================================
\tfocus = {
\t\tid = ALB_pve_royal_albanian_army
\t\ticon = GFX_goal_generic_allies_build_infantry
\t\tx = 14
\t\ty = 1
\t\tprerequisite = { focus = ALB_pve_state_of_the_nation }
\t\tcost = 10

\t\tai_will_do = { factor = 12 }

\t\tcompletion_reward = {
\t\t\tarmy_experience = 25
\t\t\tadd_doctrine_cost_reduction = {
\t\t\t\tname = ALB_pve_royal_albanian_army
\t\t\t\tcost_reduction = 0.5
\t\t\t\tuses = 2
\t\t\t\tcategory = land_doctrine
\t\t\t}
\t\t\tadd_equipment_to_stockpile = {
\t\t\t\ttype = infantry_equipment
\t\t\t\tamount = 1000
\t\t\t\tproducer = ALB
\t\t\t}
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_mountain_warfare
\t\ticon = GFX_goal_generic_special_forces
\t\tprerequisite = { focus = ALB_pve_royal_albanian_army }
\t\tx = 13
\t\ty = 2
\t\tcost = 10

\t\tai_will_do = { factor = 12 }

\t\tcompletion_reward = {
\t\t\tarmy_experience = 15
\t\t\tadd_tech_bonus = {
\t\t\t\tname = ALB_pve_mountain_warfare
\t\t\t\tbonus = 1.0
\t\t\t\tuses = 1
\t\t\t\tcategory = mountaineers_tech
\t\t\t}
\t\t\tadd_ideas = alb_pve_mountain_army_idea
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_adriatic_coast_guard
\t\ticon = GFX_goal_generic_build_navy
\t\tprerequisite = { focus = ALB_pve_royal_albanian_army }
\t\tx = 15
\t\ty = 2
\t\tcost = 10

\t\tai_will_do = { factor = 10 }

\t\tcompletion_reward = {
\t\t\tnavy_experience = 25
\t\t\t44 = {
\t\t\t\tadd_extra_state_shared_building_slots = 1
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = dockyard
\t\t\t\t\tlevel = 1
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = naval_base
\t\t\t\t\tlevel = 2
\t\t\t\t\tprovince = 11767
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t}
\t\t\tadd_equipment_to_stockpile = {
\t\t\t\ttype = convoy
\t\t\t\tamount = 15
\t\t\t\tproducer = ALB
\t\t\t}
\t\t}
\t}

\tfocus = {
\t\tid = ALB_pve_tirana_air_corps
\t\ticon = GFX_goal_generic_build_airforce
\t\tprerequisite = { focus = ALB_pve_mountain_warfare }
\t\tprerequisite = { focus = ALB_pve_adriatic_coast_guard }
\t\tx = 14
\t\ty = 3
\t\tcost = 10

\t\tai_will_do = { factor = 10 }

\t\tcompletion_reward = {
\t\t\tair_experience = 25
\t\t\t44 = {
\t\t\t\tadd_building_construction = {
\t\t\t\t\ttype = air_base
\t\t\t\t\tlevel = 2
\t\t\t\t\tinstant_build = yes
\t\t\t\t}
\t\t\t}
\t\t\tadd_tech_bonus = {
\t\t\t\tname = ALB_pve_tirana_air_corps
\t\t\t\tbonus = 1.0
\t\t\t\tuses = 1
\t\t\t\tcategory = light_fighter
\t\t\t}
\t\t}
\t}
}
"""


def write_albania_focus_tree(mod_dir: Path) -> None:
    """Write common/national_focus/albania.txt."""
    out = mod_dir / "common" / "national_focus" / "albania.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(ALB_FOCUS_TREE_TXT, encoding="utf-8")
