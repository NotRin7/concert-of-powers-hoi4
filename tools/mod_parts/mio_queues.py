#!/usr/bin/env python3
"""Optimal PvE Meta MIO trait queues (session_persistence + AI weights) for GER and ITA."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

MIO_META_QUEUES: dict[str, list[str]] = {
    # ===================== GER TANKS (5) =====================
    "GER_man_organization": [
        "GER_mio_trait_hoesch_facilities",
        "generic_mio_trait_armor_steel_working",
        "generic_mio_trait_sloped_side_armor",
        "generic_mio_trait_power_traverse",
        "generic_mio_trait_all_round_cupola",
        "generic_mio_trait_simplified_turret_design",
        "generic_mio_trait_specialist_shells",
        "generic_mio_trait_improved_gun_metallurgy",
        "GER_mio_trait_high_velocity_armament",
        "generic_mio_trait_aircraft_engines",
        "generic_mio_trait_improved_suspension",
        "GER_mio_trait_schachtellaufwerk",
    ],
    "GER_daimler_benz_organization": [
        "GER_mio_trait_hotrolled_armor",
        "generic_mio_trait_simplified_suspension",
        "generic_mio_trait_crew_ergonomics",
        "generic_mio_trait_standardized_components",
        "GER_mio_trait_versatile_chassis",
        "generic_mio_trait_command_upgrades",
        "generic_mio_trait_improved_tracks",
        "generic_mio_trait_improved_tooling",
        "generic_mio_trait_mass_production",
        "generic_mio_trait_defensive_equipment",
        "generic_mio_trait_long_barreled_guns",
        "generic_mio_trait_infantry_support_tanks",
        "GER_mio_trait_tungsten_tipped_rounds",
    ],
    "GER_henschel_organization": [
        "generic_mio_trait_single_engine",
        "generic_mio_trait_interleaved_track_wheels",
        "GER_mio_trait_steel_wheel_design",
        "generic_mio_trait_battle_tank_specifications",
        "generic_mio_trait_adaptable_turret_ring",
        "generic_mio_trait_turret_sights",
        "generic_mio_trait_close_support_role",
        "generic_mio_trait_adaptable_chassis",
        "GER_mio_trait_technical_superiority",
        "generic_mio_trait_medium_tank_specialization",
        "GER_mio_trait_telescopic_sight",
        "GER_mio_trait_involve_henschel_in_special_projects",
    ],
    "GER_porsche_organization": [
        "GER_mio_trait_multi_role_tanks",
        "generic_mio_trait_one_piece_hull_side_coverings",
        "generic_mio_trait_sloping_armor",
        "generic_mio_trait_improved_crew_ergonomics",
        "generic_mio_trait_wide_tracks",
        "generic_mio_trait_simplified_transmission_system",
        "generic_mio_trait_fully_cast_turret",
        "generic_mio_trait_simplified_layout",
        "generic_mio_trait_high_explosive_shells",
        "generic_mio_trait_fire_extinguishers",
        "generic_mio_trait_improved_engine_output",
        "GER_mio_trait_involve_porsche_in_special_projects",
    ],
    "GER_alkett_organization": [
        "generic_mio_trait_heavy_assault_gun_improvements",
        "generic_mio_trait_assault_gun_improved_tracks",
        "generic_mio_trait_medium_assault_gun_improvements",
        "generic_mio_medium_assault_gun_75_mm_43M_tank_gun",
        "generic_mio_trait_light_assault_gun_improvements",
        "generic_mio_trait_light_assault_gun_10_5_iefh_ammunition",
        "generic_mio_trait_light_assault_gun_improved_cannon_stabilization",
        "generic_mio_armor_hardening_process_assault_guns",
        "generic_mio_medium_assault_gun_low_slung_superstructure_and_fighting_compartment",
        "GER_mio_trait_sturmhaubitze",
        "GER_mio_trait_panzerjager",
    ],
    # ===================== GER SHIPS (6) =====================
    "GER_hdw_organization": [
        "GER_mio_trait_saddle_tanks",
        "GER_mio_trait_excellent_diving_performance",
        "generic_mio_trait_long_range_raiding",
        "generic_mio_trait_advanced_periscope",
        "generic_mio_trait_radar_warning_receiver",
        "generic_mio_trait_efficient_fuel_engines",
        "generic_mio_trait_highly_efficient_diesel_electric_propulsion_systems",
        "generic_mio_trait_experimental_anechoic_tiles",
        "generic_mio_trait_improved_torpedo_detonators",
        "generic_mio_trait_simplified_pressure_hull_design",
        "GER_mio_trait_ocean_u_boats",
        "GER_mio_trait_atlantic_raiders",
    ],
    "GER_blohm_und_voss_organization": [
        "generic_mio_trait_high_speed_raiding",
        "generic_mio_trait_raiding_submarines",
        "generic_mio_trait_raiding_cruisers",
        "generic_mio_trait_spotting_tops",
        "generic_mio_trait_large_torpedo_banks",
        "generic_mio_trait_mass_produced_raiders",
        "generic_mio_trait_raiding_capital_ships",
        "generic_mio_trait_long_range_engagement_ethos",
        "generic_mio_trait_raider_escort_requirements",
        "generic_mio_trait_high_speed_operation_stores",
        "GER_mio_trait_u_boat_yards",
        "GER_mio_trait_high_test_peroxide",
    ],
    "GER_deschimag_organization": [
        "GER_mio_trait_shipyard_conglomerate",
        "generic_mio_trait_fleet_escorts",
        "generic_mio_trait_escort_in_force",
        "generic_mio_trait_mass_production",
        "GER_mio_trait_krupp_contacts",
        "generic_mio_trait_anti_air_layout",
        "generic_mio_trait_gyro_stabilized_mounts",
        "generic_mio_trait_improved_light_gun_mounting",
        "generic_mio_trait_improved_anti_air_gun_mounting",
        "GER_mio_trait_armored_design",
        "generic_mio_trait_submarine_hunters",
    ],
    "GER_germaniawerft_organization": [
        "generic_mio_trait_primary_battery_layout",
        "generic_mio_trait_super_heavy_shells",
        "generic_mio_trait_secondary_battery_layout",
        "generic_mio_trait_anti_air_layout",
        "generic_mio_trait_gyro_stabilized_mounts",
        "generic_mio_trait_secondary_fire_director_control",
        "generic_mio_trait_external_armor_belt",
        "generic_mio_trait_hardened_critical_components",
        "generic_mio_trait_advanced_hydrodynamic_design",
        "generic_mio_trait_combat_information_center",
        "GER_mio_trait_history_of_battleships",
        "GER_mio_trait_krupp_guns",
        "GER_mio_trait_h_class_battleships",
    ],
    "GER_deutsche_werke_organization": [
        "generic_mio_trait_high_speed_cruising",
        "GER_mio_trait_raider_doctrine",
        "generic_mio_trait_splinter_protection",
        "GER_mio_trait_fast_raiders",
        "GER_mio_trait_carrier_raiders",
        "generic_mio_trait_secondary_fire_director_control",
        "generic_mio_trait_rapid_fire_guns",
        "generic_mio_trait_advanced_fitting_works",
        "generic_mio_trait_flight_deck_edge_aa_mounts",
        "generic_mio_trait_gyro_stabilized_mounts",
        "generic_mio_trait_carrier_flight_operations_center",
    ],
    "GER_kriegsmarinewerft_wilhelmshaven_organization": [
        "GER_mio_trait_upgrade_panzerschiffs",
        "GER_mio_trait_innovative_battleship_designs",
        "generic_mio_trait_foam_fire_extinguishers",
        "generic_mio_trait_advanced_scanners",
        "generic_mio_trait_high_velocity_guns",
        "generic_mio_trait_deck_guns",
        "generic_mio_trait_heavy_armored_hull",
        "generic_mio_trait_counter_flooding_system",
        "generic_mio_trait_bulkhead_shoring_procedure",
        "generic_mio_trait_high_powered_steering",
        "generic_mio_trait_isolated_firemains",
        "generic_mio_trait_anti_torpedo_bulge",
        "GER_mio_trait_historical_shipyard",
    ],
    # ===================== GER AIRCRAFT (8) =====================
    "GER_messerschmitt_organization": [
        "generic_mio_trait_liquid_cooled_engines",
        "generic_mio_trait_advanced_aerodynamics",
        "generic_mio_trait_fuselage_ordinance_rack",
        "generic_mio_trait_ongoing_developmental_upgrades",
        "generic_mio_trait_heavier_airframe",
        "GER_mio_trait_fuselage_based_weapons",
        "generic_mio_trait_fighter_specialization",
        "generic_mio_trait_fighter_expertise",
        "generic_mio_trait_expanded_production_facilities",
        "GER_mio_trait_maintenance_first_design",
        "GER_mio_trait_aerodynamic_research_insitute",
    ],
    "GER_junkers_organization": [
        "generic_mio_trait_gull_wings",
        "generic_mio_trait_air_brakes",
        "generic_mio_trait_bombs",
        "generic_mio_trait_heavily_armed_aircraft",
        "generic_mio_heat_bombs",
        "generic_mio_cluster_bombs",
        "generic_mio_trait_canopies_and_firewalls",
        "generic_mio_trait_automatic_pull_out",
        "GER_mio_trait_90_degree_dives",
        "generic_mio_trait_selectional_construction",
        "GER_mio_trait_psychological_warfare",
    ],
    "GER_focke_wulf_organization": [
        "generic_mio_trait_extra_cargo_doors",
        "generic_mio_trait_high_capacity_ammunition",
        "generic_mio_trait_variable_dihedral",
        "generic_mio_trait_low_drag_wings",
        "generic_mio_trait_anti_interception_tactics",
        "generic_mio_trait_large_rudders_and_flaps",
        "generic_mio_trait_long_range_modifications",
        "generic_mio_trait_heavy_fighters",
        "GER_mio_trait_long_nose_design",
        "GER_mio_trait_radial_engine",
        "generic_mio_trait_advanced_production_techniques",
        "generic_mio_trait_long_range_fighters",
    ],
    "GER_heinkel_organization": [
        "generic_mio_trait_reinforced_frames",
        "generic_mio_trait_standardized_alloys",
        "generic_mio_trait_transport_conversions",
        "generic_mio_trait_drop_hammer_alloy_straining",
        "generic_mio_trait_refined_secondary_aluminium",
        "GER_mio_trait_doppel_blitz",
        "generic_mio_trait_extended_rear_fuselage",
        "generic_mio_trait_auto_levelled_bombsights",
        "generic_mio_trait_cockpit_controlled_remote_gun_turrets",
        "generic_mio_trait_flying_fortress",
        "generic_mio_trait_pressurized_cockpit",
        "GER_mio_trait_stepless_cockpit",
    ],
    "GER_dornier_organization": [
        "generic_mio_trait_mixed_material_construction",
        "generic_mio_trait_multi_role_transport",
        "generic_mio_trait_extra_machine_guns",
        "generic_mio_trait_reinforced_wing_braces",
        "generic_mio_trait_expanded_cockpit",
        "generic_mio_trait_streamlined_fuselage",
        "generic_mio_trait_adaptable_build",
        "generic_mio_trait_refined_engines",
        "GER_mio_trait_schnellbomber_doctrine",
        "generic_mio_trait_narrow_build",
        "generic_mio_trait_skip_bombing",
        "GER_mio_trait_flying_boat_specialist",
    ],
    "GER_arado_flugzeugwerke_organization": [
        "generic_mio_trait_armored_cockpit",
        "generic_mio_trait_escort_designs",
        "generic_mio_trait_medium_airframe",
        "generic_mio_trait_transport_duties",
        "generic_mio_trait_variable_pitch_propellers",
        "generic_mio_trait_upgraded_engines",
        "generic_mio_trait_lengthened_wings",
        "generic_mio_trait_not_enough_guns_never_enough_guns",
        "generic_mio_trait_bubble_canopy",
        "generic_mio_trait_fighter_specialization",
        "generic_mio_trait_upgraded_air_air_weapons",
    ],
    "GER_fieseler_organization": [
        "generic_mio_trait_navigation_equipment",
        "generic_mio_trait_internal_torpedo_mountings",
        "generic_mio_trait_high_speed_torpedo_release",
        "generic_mio_trait_reinforced_fuselage",
        "generic_mio_strength_wing_design",
        "generic_mio_larger_bomb_loads",
        "generic_mio_air_cooled_engines",
        "generic_mio_multi_stage_super_charger",
        "generic_mio_water_injection",
        "generic_mio_advanced_materials",
    ],
    "GER_focke_achgelis_organization": [
        "generic_mio_trait_side_venting_exhaust",
        "generic_mio_trait_improved_engine",
        "generic_mio_trait_mass_production_certification",
        "generic_mio_trait_single_rotor_innovations",
        "generic_mio_trait_co_axial_rotors",
    ],
    # ===================== GER MATERIEL (6) =====================
    "GER_mauser_organization": [
        "GER_mio_trait_export_models",
        "generic_mio_trait_reinforced_stocks",
        "GER_mio_trait_karabiner",
        "generic_mio_trait_semi_auto",
        "generic_mio_trait_advanced_barrel_forging",
        "generic_mio_trait_mass_rifle_production",
        "generic_mio_trait_drum_pattern_sights",
        "generic_mio_trait_quality_materials",
        "generic_mio_trait_improved_small_arms_bullet_design",
        "generic_mio_trait_heavy_anti_armor_ammunition",
        "GER_mio_trait_sturmgewehr",
    ],
    "GER_rheinmetall_organization": [
        "generic_mio_trait_rapid_fire",
        "GER_mio_trait_3_7_cm_pak",
        "generic_mio_trait_mobile_limbers",
        "generic_mio_trait_improved_hydraulic_recoil_system",
        "generic_mio_trait_sliding_breech_block",
        "generic_mio_trait_advanced_barrel_forging",
        "generic_mio_trait_gun_mass_production",
        "generic_mio_trait_big_guns",
        "generic_mio_trait_super_charges",
        "generic_mio_trait_light_weight_barrels",
        "GER_mio_trait_7_5_cm_pak",
        "GER_mio_trait_dual_recoil_mechanism",
    ],
    "GER_opel_organization": [
        "generic_mio_trait_steel_cargo_bed",
        "generic_mio_trait_all_wheel_drive",
        "generic_mio_trait_attached_wood_gas_generator",
        "generic_mio_trait_medium_machinegun_mounts",
        "generic_mio_trait_armored_pulpit_mount",
        "generic_mio_trait_heavy_machinegun_mount",
        "generic_mio_trait_closed_chassi",
        "generic_mio_trait_bulletproof_panels",
        "generic_mio_trait_light_flame_projectors",
        "GER_mio_trait_continental_ag_tires",
        "GER_mio_trait_ford_facilities",
        "GER_mio_trait_efficiency_in_mass_production",
    ],
    "GER_carl_walther_organization": [
        "generic_mio_trait_private_scientists_program",
        "generic_mio_trait_private_tenders",
        "GER_mio_trait_policiary_equipment",
        "generic_mio_trait_material_recycling",
        "generic_mio_trait_high_quality_material_blend",
        "generic_mio_trait_mass_production",
        "generic_mio_trait_efficient_scale_up",
        "GER_mio_trait_innovative_safety_features",
        "generic_mio_trait_small_sidearms",
        "generic_mio_trait_light_mortar",
        "generic_mio_trait_anti_tank_rifle",
    ],
    "GER_auto_union_organization": [
        "generic_mio_trait_simplified_suspension",
        "generic_mio_trait_crew_ergonomics",
        "generic_mio_trait_standardized_components",
        "generic_mio_trait_reinforced_wheels",
        "generic_mio_trait_command_upgrades",
        "generic_mio_trait_improved_tooling",
        "GER_mio_trait_racing_pedigree",
        "GER_mio_trait_military_exclusivity",
        "generic_mio_trait_mass_production",
        "generic_mio_trait_defensive_equipment",
        "generic_mio_trait_long_barreled_guns",
        "generic_mio_trait_officer_support_car",
    ],
    "GER_henschel_kassel_organization": [
        "generic_mio_trait_joint_stock_scheme",
        "generic_rapid_production_upscaling",
        "generic_mio_trait_improved_axle_fitting",
        "generic_mio_trait_simplified_rail_carrier",
        "generic_mio_trait_ugly_ducklings",
        "generic_mio_trait_quick_design_turnarounds",
        "generic_mio_trait_train_production_at_scale",
        "generic_mio_trait_machine_assembly",
        "generic_mio_trait_material_improvements",
        "generic_mio_trait_additional_flak_wagons",
        "GER_mio_trait_lokomotivfabrik_floridsdorf",
    ],
    # ===================== CZE GERMAN MIOS (4) =====================
    "CZE_skoda_works_german_organization": [
        "generic_mio_trait_enemy_tank_refitting",
        "generic_mio_trait_efficient_scrap_recycling",
        "generic_mio_trait_high_volume_smelter",
        "generic_mio_trait_high_powered_engine_production",
        "generic_mio_trait_heavy_duty_machine_tools",
        "generic_mio_trait_multi_plant_cooperation",
        "generic_mio_trait_plant_tech_exchange",
        "generic_mio_trait_24h_rotation_shifts",
        "generic_mio_trait_long_distance_escort",
        "generic_mio_trait_barrels_of_hell",
        "CZE_mio_trait_experienced_manufacturer_skoda_works_german",
    ],
    "CZE_bohmische_mahrische_maschinenfabrik_ag_german_organization": [
        "CZE_mio_trait_mobile_tank_destroyers",
        "CZE_mio_trait_light_tank_destroyer_artillery_gun_combo",
        "CZE_mio_trait_multi_purpose_ammunition_tank_destoryer",
        "CZE_mio_trait_medium_tank_hunters_tank_destoryer",
        "CZE_mio_trait_armor_reinforced_sloped_armor_tank_destroyer",
        "CZE_mio_trait_rear_and_low_ammo_compartment_tank_destroyer",
        "CZE_mio_trait_heavy_mobile_siege_cannons",
        "CZE_mio_trait_sturmhaubitze",
        "CZE_mio_trait_tank_destroyer_gun_improved_tracks",
        "CZE_mio_trait_panzer_38t_chassis_conversion",
        "CZE_mio_trait_medium_tank_destroyer_gun_high_velocity_rounds",
    ],
    "CZE_avia_german_organization": [
        "CZE_mio_trait_walter_co_german",
        "CZE_mio_trait_messerschmitt_integration",
        "generic_mio_trait_metal_skin",
        "generic_mio_trait_bigger_engines",
        "generic_mio_trait_fuel_injection_engines",
        "generic_mio_trait_cantilever_wing_structure",
        "generic_mio_trait_minimum_weapon_requirements",
        "generic_mio_trait_shortened_wings",
        "generic_mio_trait_interceptor",
        "generic_mio_trait_stiffened_wings",
        "generic_mio_trait_fighter_interceptors",
    ],
    "CZE_ceska_zbrojovka_uhersky_brod_organization": [
        "CZE_mio_trait_box_mags",
        "CZE_mio_trait_larger_calibers",
        "CZE_mio_trait_maintain_current_firing_mechanism",
        "CZE_mio_trait_reduce_use_of_wooden_parts",
        "CZE_mio_trait_stamp_steel_components",
        "CZE_mio_trait_simplified_barrel_forging",
        "CZE_mio_trait_anti_tank_rifles",
        "CZE_mio_trait_improved_barrel_cooling",
        "CZE_mio_minimalist_gun_designs",
        "CZE_mio_trait_additional_ammo_storage",
        "CZE_mio_trait_easier_gun_maintance",
        "CZE_mio_trait_cannon_improvements",
    ],
    # ===================== ITA TANKS & SHIPS (6) =====================
    "ITA_fiat_organization": [
        "generic_mio_trait_simplified_suspension",
        "generic_mio_trait_crew_ergonomics",
        "generic_mio_trait_standardized_components",
        "generic_mio_trait_command_upgrades",
        "generic_mio_trait_improved_tracks",
        "generic_mio_trait_improved_tooling",
        "generic_mio_trait_mass_production",
        "generic_mio_trait_defensive_equipment",
        "generic_mio_trait_long_barreled_guns",
        "generic_mio_trait_infantry_support_tanks",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_crda_organization": [
        "generic_mio_trait_primary_battery_layout",
        "generic_mio_trait_super_heavy_shells",
        "generic_mio_trait_secondary_battery_layout",
        "generic_mio_trait_anti_air_layout",
        "generic_mio_trait_gyro_stabilized_mounts",
        "generic_mio_trait_secondary_fire_director_control",
        "generic_mio_trait_external_armor_belt",
        "generic_mio_trait_hardened_critical_components",
        "generic_mio_trait_advanced_hydrodynamic_design",
        "generic_mio_trait_combat_information_center",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_cantiere_oto_organization": [
        "generic_mio_trait_fleet_escorts",
        "generic_mio_trait_escort_in_force",
        "generic_mio_trait_mass_production",
        "generic_mio_trait_anti_air_layout",
        "generic_mio_trait_gyro_stabilized_mounts",
        "generic_mio_trait_improved_light_gun_mounting",
        "generic_mio_trait_improved_anti_air_gun_mounting",
        "generic_mio_trait_submarine_hunters",
        "generic_mio_trait_high_speed_mine_hunting_equipment",
        "generic_mio_trait_advanced_hydrodynamic_design",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_navalmeccanica_organization": [
        "generic_mio_trait_foam_fire_extinguishers",
        "generic_mio_trait_advanced_scanners",
        "generic_mio_trait_high_velocity_guns",
        "generic_mio_trait_deck_guns",
        "generic_mio_trait_heavy_armored_hull",
        "generic_mio_trait_counter_flooding_system",
        "generic_mio_trait_bulkhead_shoring_procedure",
        "generic_mio_trait_high_powered_steering",
        "generic_mio_trait_isolated_firemains",
        "generic_mio_trait_anti_torpedo_bulge",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_cantiere_navale_di_ancona_organization": [
        "generic_mio_trait_high_speed_raiding",
        "generic_mio_trait_raiding_submarines",
        "generic_mio_trait_raiding_cruisers",
        "generic_mio_trait_spotting_tops",
        "generic_mio_trait_large_torpedo_banks",
        "generic_mio_trait_mass_produced_raiders",
        "generic_mio_trait_raiding_capital_ships",
        "generic_mio_trait_long_range_engagement_ethos",
        "generic_mio_trait_raider_escort_requirements",
        "generic_mio_trait_high_speed_operation_stores",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_cantieri_navali_tosi_organization": [
        "generic_mio_trait_long_range_raiding",
        "generic_mio_trait_advanced_periscope",
        "generic_mio_trait_radar_warning_receiver",
        "generic_mio_trait_efficient_fuel_engines",
        "generic_mio_trait_highly_efficient_diesel_electric_propulsion_systems",
        "generic_mio_trait_experimental_anechoic_tiles",
        "generic_mio_trait_improved_torpedo_detonators",
        "generic_mio_trait_simplified_pressure_hull_design",
        "generic_mio_trait_emergency_main_ballast_tank_blow",
        "generic_mio_trait_crash_dive_flood_tanks",
        "ITA_mio_trait_new_industrialization_program",
    ],
    # ===================== ITA AIRCRAFT (7) =====================
    "ITA_macchi_organization": [
        "generic_mio_trait_liquid_cooled_engines",
        "generic_mio_trait_advanced_aerodynamics",
        "generic_mio_trait_fuselage_ordinance_rack",
        "generic_mio_trait_ongoing_developmental_upgrades",
        "generic_mio_trait_heavier_airframe",
        "generic_mio_trait_fighter_specialization",
        "generic_mio_trait_fighter_expertise",
        "generic_mio_trait_expanded_production_facilities",
        "generic_mio_trait_fixed_tailwheels",
        "generic_mio_trait_removable_wings",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_savoia_marchetti_organization": [
        "ITA_mio_trait_special_aerotorpedoes_unit",
        "ITA_mio_trait_air_race_pedigree",
        "generic_mio_trait_armored_cockpit",
        "generic_mio_trait_escort_designs",
        "generic_mio_trait_medium_airframe",
        "generic_mio_trait_transport_duties",
        "generic_mio_trait_reinforced_wing_hardpoints",
        "generic_mio_trait_variable_pitch_propellers",
        "generic_mio_trait_upgraded_engines",
        "generic_mio_trait_lengthened_wings",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_caproni_organization": [
        "generic_mio_trait_gull_wings",
        "generic_mio_trait_air_brakes",
        "generic_mio_trait_bombs",
        "generic_mio_trait_heavily_armed_aircraft",
        "generic_mio_heat_bombs",
        "generic_mio_cluster_bombs",
        "generic_mio_trait_canopies_and_firewalls",
        "generic_mio_trait_automatic_pull_out",
        "generic_mio_trait_selectional_construction",
        "generic_mio_trait_low_altitude_attacks",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_piaggio_organization": [
        "generic_mio_trait_reinforced_frames",
        "generic_mio_trait_standardized_alloys",
        "generic_mio_trait_transport_conversions",
        "generic_mio_trait_drop_hammer_alloy_straining",
        "generic_mio_trait_refined_secondary_aluminium",
        "generic_mio_trait_extended_rear_fuselage",
        "generic_mio_trait_auto_levelled_bombsights",
        "generic_mio_trait_cockpit_controlled_remote_gun_turrets",
        "generic_mio_trait_flying_fortress",
        "generic_mio_trait_pressurized_cockpit",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_imam_organization": [
        "generic_mio_trait_mixed_material_construction",
        "generic_mio_trait_multi_role_transport",
        "generic_mio_trait_extra_machine_guns",
        "generic_mio_trait_reinforced_wing_braces",
        "generic_mio_trait_expanded_cockpit",
        "generic_mio_trait_streamlined_fuselage",
        "generic_mio_trait_adaptable_build",
        "generic_mio_trait_refined_engines",
        "generic_mio_trait_narrow_build",
        "generic_mio_trait_skip_bombing",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_crda_cant_organization": [
        "generic_mio_trait_navigation_equipment",
        "generic_mio_trait_internal_torpedo_mountings",
        "generic_mio_trait_high_speed_torpedo_release",
        "generic_mio_trait_reinforced_fuselage",
        "generic_mio_strength_wing_design",
        "generic_mio_larger_bomb_loads",
        "generic_mio_air_cooled_engines",
        "generic_mio_multi_stage_super_charger",
        "generic_mio_water_injection",
        "generic_mio_advanced_materials",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_fiat_aviazione_organization": [
        "generic_mio_trait_extra_cargo_doors",
        "generic_mio_trait_high_capacity_ammunition",
        "generic_mio_trait_variable_dihedral",
        "generic_mio_trait_low_drag_wings",
        "ITA_mio_trait_high_altitude_fighter_development",
        "generic_mio_trait_anti_interception_tactics",
        "generic_mio_trait_large_rudders_and_flaps",
        "generic_mio_trait_long_range_modifications",
        "generic_mio_trait_heavy_fighters",
        "generic_mio_trait_advanced_production_techniques",
        "generic_mio_trait_long_range_fighters",
        "ITA_mio_trait_new_industrialization_program",
    ],
    # ===================== ITA MATERIEL (6) =====================
    "ITA_beretta_organization": [
        "generic_mio_trait_reinforced_stocks",
        "generic_mio_trait_semi_auto",
        "generic_mio_trait_advanced_barrel_forging",
        "generic_mio_trait_mass_rifle_production",
        "generic_mio_trait_drum_pattern_sights",
        "generic_mio_trait_quality_materials",
        "generic_mio_trait_improved_small_arms_bullet_design",
        "generic_mio_trait_heavy_anti_armor_ammunition",
        "generic_mio_trait_vehicle_mounted_capabilities",
        "generic_mio_trait_medium_machineguns",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_breda_organization": [
        "generic_mio_trait_rapid_fire",
        "generic_mio_trait_mobile_limbers",
        "generic_mio_trait_improved_hydraulic_recoil_system",
        "generic_mio_trait_sliding_breech_block",
        "generic_mio_trait_advanced_barrel_forging",
        "generic_mio_trait_gun_mass_production",
        "generic_mio_trait_big_guns",
        "generic_mio_trait_super_charges",
        "generic_mio_trait_light_weight_barrels",
        "generic_mio_trait_advanced_trajectory_calculations",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_lancia_organization": [
        "generic_mio_trait_steel_cargo_bed",
        "generic_mio_trait_all_wheel_drive",
        "generic_mio_trait_attached_wood_gas_generator",
        "generic_mio_trait_medium_machinegun_mounts",
        "generic_mio_trait_armored_pulpit_mount",
        "generic_mio_trait_heavy_machinegun_mount",
        "generic_mio_trait_closed_chassi",
        "generic_mio_trait_bulletproof_panels",
        "generic_mio_trait_light_flame_projectors",
        "generic_mio_trait_land_mine_racks",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_officine_meccaniche_organization": [
        "ITA_mio_trait_new_ricostruzione_iundustriale_motorized",
        "ITA_mio_trait_new_ricostruzione_iundustriale_mechanized",
        "generic_mio_trait_steel_cargo_bed",
        "generic_mio_trait_all_wheel_drive",
        "generic_mio_trait_attached_wood_gas_generator",
        "generic_mio_trait_medium_machinegun_mounts",
        "generic_mio_trait_armored_pulpit_mount",
        "generic_mio_trait_heavy_machinegun_mount",
        "generic_mio_trait_closed_chassi",
        "generic_mio_trait_bulletproof_panels",
        "generic_mio_trait_light_flame_projectors",
    ],
    "ITA_brescia_arsenal_organization": [
        "generic_mio_trait_private_scientists_program",
        "generic_mio_trait_private_tenders",
        "generic_mio_trait_material_recycling",
        "generic_mio_trait_high_quality_material_blend",
        "generic_mio_trait_mass_production",
        "generic_mio_trait_efficient_scale_up",
        "generic_mio_trait_small_sidearms",
        "generic_mio_trait_light_mortar",
        "generic_mio_trait_pontoons",
        "generic_mio_trait_anti_tank_rifle",
        "ITA_mio_trait_new_industrialization_program",
    ],
    "ITA_ansaldo_train_organization": [
        "generic_mio_trait_joint_stock_scheme",
        "generic_rapid_production_upscaling",
        "generic_mio_trait_improved_axle_fitting",
        "generic_mio_trait_simplified_rail_carrier",
        "generic_mio_trait_ugly_ducklings",
        "generic_mio_trait_quick_design_turnarounds",
        "generic_mio_trait_train_production_at_scale",
        "generic_mio_trait_machine_assembly",
        "generic_mio_trait_material_improvements",
        "generic_mio_trait_additional_flak_wagons",
        "ITA_mio_trait_new_ricostruzione_iundustriale",
    ],
    # ===================== JAP TANKS & ASSAULT (4) =====================
    "JAP_osaka_army_arsenal_organization": [
        "generic_mio_trait_simplified_suspension",
        "generic_mio_trait_crew_ergonomics",
        "generic_mio_trait_standardized_components",
        "generic_mio_trait_command_upgrades",
        "generic_mio_trait_improved_tracks",
        "generic_mio_trait_improved_tooling",
        "generic_mio_trait_mass_production",
        "generic_mio_trait_defensive_equipment",
        "generic_mio_trait_long_barreled_guns",
        "generic_mio_trait_infantry_support_tanks",
        "JAP_mio_trait_military_arsenal_trait",
    ],
    "JAP_sagami_army_arsenal_organization": [
        "generic_mio_trait_armor_steel_working",
        "generic_mio_trait_sloped_side_armor",
        "generic_mio_trait_power_traverse",
        "generic_mio_trait_all_round_cupola",
        "generic_mio_trait_simplified_turret_design",
        "generic_mio_trait_specialist_shells",
        "generic_mio_trait_improved_gun_metallurgy",
        "generic_mio_trait_advanced_shells",
        "generic_mio_trait_aircraft_engines",
        "generic_mio_trait_improved_suspension",
        "JAP_mio_trait_military_arsenal_trait",
    ],
    "JAP_mitsubishi_heavy_industries_organization": [
        "generic_mio_trait_single_engine",
        "generic_mio_trait_interleaved_track_wheels",
        "generic_mio_trait_battle_tank_specifications",
        "generic_mio_trait_adaptable_turret_ring",
        "generic_mio_trait_turret_sights",
        "generic_mio_trait_close_support_role",
        "generic_mio_trait_adaptable_chassis",
        "generic_mio_trait_medium_tank_specialization",
        "generic_mio_trait_thick_armor",
        "generic_mio_trait_even_thicker_armor",
        "JAP_mio_trait_zaibatsu_production_capabilities_trait",
    ],
    "JAP_hitachi_arms_department_organization": [
        "generic_mio_trait_heavy_assault_gun_improvements",
        "generic_mio_trait_assault_gun_improved_tracks",
        "generic_mio_trait_medium_assault_gun_improvements",
        "generic_mio_medium_assault_gun_75_mm_43M_tank_gun",
        "generic_mio_trait_light_assault_gun_improvements",
        "generic_mio_trait_light_assault_gun_10_5_iefh_ammunition",
        "generic_mio_trait_light_assault_gun_improved_cannon_stabilization",
        "generic_mio_armor_hardening_process_assault_guns",
        "generic_mio_medium_assault_gun_low_slung_superstructure_and_fighting_compartment",
    ],
    # ===================== JAP SHIPS (6) =====================
    "JAP_kure_naval_arsenal_organization": [
        "generic_mio_trait_primary_battery_layout",
        "generic_mio_trait_super_heavy_shells",
        "generic_mio_trait_secondary_battery_layout",
        "JAP_mio_trait_enhanced_optics",
        "generic_mio_trait_anti_air_layout",
        "generic_mio_trait_gyro_stabilized_mounts",
        "generic_mio_trait_secondary_fire_director_control",
        "generic_mio_trait_external_armor_belt",
        "generic_mio_trait_hardened_critical_components",
        "JAP_mio_trait_rapid_counterflooding_system",
        "generic_mio_trait_combat_information_center",
        "JAP_mio_trait_naval_arsenal_trait",
    ],
    "JAP_yokosuka_naval_arsenal_organization": [
        "generic_mio_trait_high_speed_cruising",
        "generic_mio_trait_splinter_protection",
        "generic_mio_trait_transom_stern",
        "generic_mio_trait_secondary_fire_director_control",
        "generic_mio_trait_rapid_fire_guns",
        "generic_mio_trait_advanced_fitting_works",
        "generic_mio_trait_flight_deck_edge_aa_mounts",
        "generic_mio_trait_gyro_stabilized_mounts",
        "generic_mio_trait_carrier_flight_operations_center",
        "generic_mio_trait_primary_fire_director_control",
        "JAP_mio_trait_naval_arsenal_trait",
    ],
    "JAP_kawasaki_dockyards_organization": [
        "generic_mio_trait_high_speed_raiding",
        "generic_mio_trait_raiding_submarines",
        "generic_mio_trait_raiding_cruisers",
        "generic_mio_trait_spotting_tops",
        "generic_mio_trait_large_torpedo_banks",
        "generic_mio_trait_mass_produced_raiders",
        "generic_mio_trait_raiding_capital_ships",
        "generic_mio_trait_long_range_engagement_ethos",
        "generic_mio_trait_raider_escort_requirements",
        "generic_mio_trait_high_speed_operation_stores",
        "JAP_mio_trait_zaibatsu_production_capabilities_trait",
    ],
    "JAP_maizuru_naval_arsenal_organization": [
        "generic_mio_trait_fleet_escorts",
        "JAP_mio_trait_torpedo_reloads",
        "generic_mio_trait_escort_in_force",
        "generic_mio_trait_mass_production",
        "generic_mio_trait_anti_air_layout",
        "generic_mio_trait_gyro_stabilized_mounts",
        "generic_mio_trait_improved_light_gun_mounting",
        "generic_mio_trait_submarine_hunters",
        "generic_mio_trait_high_speed_mine_hunting_equipment",
        "JAP_mio_trait_high_pressure_boilers",
        "JAP_mio_trait_type_94_fire_control",
        "JAP_mio_trait_naval_arsenal_trait",
    ],
    "JAP_sasebo_naval_arsenal_organization": [
        "generic_mio_trait_high_speed_raiding",
        "generic_mio_trait_raiding_submarines",
        "JAP_mio_trait_torpedo_reloads",
        "generic_mio_trait_raiding_cruisers",
        "generic_mio_trait_spotting_tops",
        "JAP_mio_trait_type_97_torpedo_control_director",
        "generic_mio_trait_large_torpedo_banks",
        "generic_mio_trait_mass_produced_raiders",
        "generic_mio_trait_raiding_capital_ships",
        "generic_mio_trait_long_range_engagement_ethos",
        "JAP_mio_trait_naval_arsenal_trait",
    ],
    "JAP_mitsubishi_kobe_shipyard_organization": [
        "generic_mio_trait_long_range_raiding",
        "generic_mio_trait_advanced_periscope",
        "generic_mio_trait_radar_warning_receiver",
        "generic_mio_trait_efficient_fuel_engines",
        "generic_mio_trait_highly_efficient_diesel_electric_propulsion_systems",
        "generic_mio_trait_experimental_anechoic_tiles",
        "generic_mio_trait_improved_torpedo_detonators",
        "generic_mio_trait_simplified_pressure_hull_design",
        "generic_mio_trait_emergency_main_ballast_tank_blow",
        "generic_mio_trait_crash_dive_flood_tanks",
        "JAP_mio_trait_zaibatsu_production_capabilities_trait",
    ],
    # ===================== JAP AIRCRAFT (8) =====================
    "JAP_mitsubishi_organization": [
        "generic_mio_trait_metal_skin",
        "generic_mio_trait_bigger_engines",
        "generic_mio_trait_fuel_injection_engines",
        "generic_mio_trait_cantilever_wing_structure",
        "generic_mio_trait_minimum_weapon_requirements",
        "generic_mio_trait_shortened_wings",
        "generic_mio_trait_interceptor",
        "generic_mio_trait_stiffened_wings",
        "generic_mio_trait_fighter_interceptors",
        "generic_mio_trait_high_octane_fuels",
        "JAP_mio_trait_zaibatsu_production_capabilities_trait",
    ],
    "JAP_aichi_organization": [
        "generic_mio_trait_extra_cargo_doors",
        "generic_mio_trait_high_capacity_ammunition",
        "generic_mio_trait_variable_dihedral",
        "generic_mio_trait_low_drag_wings",
        "generic_mio_trait_anti_interception_tactics",
        "generic_mio_trait_large_rudders_and_flaps",
        "generic_mio_trait_long_range_modifications",
        "generic_mio_trait_heavy_fighters",
        "generic_mio_trait_improved_air_frame_strength",
        "generic_mio_trait_advanced_production_techniques",
        "generic_mio_trait_long_range_fighters",
    ],
    "JAP_nakajima_organization": [
        "generic_mio_trait_reinforced_frames",
        "generic_mio_trait_standardized_alloys",
        "generic_mio_trait_transport_conversions",
        "generic_mio_trait_drop_hammer_alloy_straining",
        "generic_mio_trait_refined_secondary_aluminium",
        "generic_mio_trait_extended_rear_fuselage",
        "generic_mio_trait_auto_levelled_bombsights",
        "generic_mio_trait_cockpit_controlled_remote_gun_turrets",
        "generic_mio_trait_flying_fortress",
        "generic_mio_trait_pressurized_cockpit",
        "JAP_mio_trait_zaibatsu_production_capabilities_trait",
        "JAP_mio_trait_special_government_contracts_nakajima_trait",
    ],
    "JAP_yokosuka_organization": [
        "generic_mio_trait_navigation_equipment",
        "generic_mio_trait_internal_torpedo_mountings",
        "generic_mio_trait_high_speed_torpedo_release",
        "generic_mio_trait_reinforced_fuselage",
        "generic_mio_strength_wing_design",
        "generic_mio_larger_bomb_loads",
        "generic_mio_air_cooled_engines",
        "generic_mio_multi_stage_super_charger",
        "generic_mio_water_injection",
        "generic_mio_advanced_materials",
        "JAP_mio_trait_naval_arsenal_trait",
        "JAP_mio_trait_type_91_aerial_torpedo_integration",
    ],
    "JAP_kawanishi_aircraft_company_organization": [
        "generic_mio_trait_armored_cockpit",
        "generic_mio_trait_escort_designs",
        "generic_mio_trait_medium_airframe",
        "generic_mio_trait_transport_duties",
        "generic_mio_trait_reinforced_wing_hardpoints",
        "generic_mio_trait_variable_pitch_propellers",
        "generic_mio_trait_upgraded_engines",
        "generic_mio_trait_lengthened_wings",
        "generic_mio_trait_not_enough_guns_never_enough_guns",
        "generic_mio_trait_bubble_canopy",
        "generic_mio_trait_bomber_specialization",
    ],
    "JAP_kawasaki_aircraft_industries_organization": [
        "generic_mio_trait_mixed_material_construction",
        "generic_mio_trait_multi_role_transport",
        "generic_mio_trait_extra_machine_guns",
        "generic_mio_trait_reinforced_wing_braces",
        "generic_mio_trait_expanded_cockpit",
        "generic_mio_trait_streamlined_fuselage",
        "generic_mio_trait_adaptable_build",
        "generic_mio_trait_refined_engines",
        "generic_mio_trait_narrow_build",
        "generic_mio_trait_skip_bombing",
        "JAP_mio_trait_zaibatsu_production_capabilities_trait",
    ],
    "JAP_tachikawa_aircraft_company_organization": [
        "generic_mio_trait_gull_wings",
        "generic_mio_trait_air_brakes",
        "generic_mio_trait_bombs",
        "generic_mio_trait_heavily_armed_aircraft",
        "generic_mio_heat_bombs",
        "generic_mio_cluster_bombs",
        "generic_mio_trait_canopies_and_firewalls",
        "generic_mio_trait_automatic_pull_out",
        "generic_mio_trait_selectional_construction",
        "generic_mio_trait_low_altitude_attacks",
    ],
    "JAP_kayaba_industry_organization": [
        "generic_mio_trait_side_venting_exhaust",
        "generic_mio_trait_improved_engine",
        "generic_mio_trait_mass_production_certification",
        "generic_mio_trait_single_rotor_innovations",
        "generic_mio_trait_co_axial_rotors",
    ],
    # ===================== JAP MATERIEL (6) =====================
    "JAP_kokura_arsenal_organization": [
        "generic_mio_trait_reinforced_stocks",
        "generic_mio_trait_semi_auto",
        "generic_mio_trait_advanced_barrel_forging",
        "generic_mio_trait_mass_rifle_production",
        "generic_mio_trait_drum_pattern_sights",
        "generic_mio_trait_quality_materials",
        "generic_mio_trait_improved_small_arms_bullet_design",
        "generic_mio_trait_heavy_anti_armor_ammunition",
        "generic_mio_trait_vehicle_mounted_capabilities",
        "generic_mio_trait_medium_machineguns",
        "JAP_mio_trait_military_arsenal_trait",
    ],
    "JAP_osaka_army_arsenal_artillery_organization": [
        "generic_mio_trait_rapid_fire",
        "generic_mio_trait_mobile_limbers",
        "generic_mio_trait_improved_hydraulic_recoil_system",
        "generic_mio_trait_sliding_breech_block",
        "generic_mio_trait_advanced_barrel_forging",
        "generic_mio_trait_gun_mass_production",
        "generic_mio_trait_big_guns",
        "generic_mio_trait_super_charges",
        "generic_mio_trait_light_weight_barrels",
        "generic_mio_trait_advanced_trajectory_calculations",
        "JAP_mio_trait_military_arsenal_trait",
    ],
    "JAP_nissan_organization": [
        "JAP_mio_trait_cooperation_with_kurogane",
        "generic_mio_trait_steel_cargo_bed",
        "generic_mio_trait_all_wheel_drive",
        "generic_mio_trait_attached_wood_gas_generator",
        "generic_mio_trait_medium_machinegun_mounts",
        "generic_mio_trait_armored_pulpit_mount",
        "generic_mio_trait_heavy_machinegun_mount",
        "generic_mio_trait_closed_chassi",
        "generic_mio_trait_bulletproof_panels",
        "generic_mio_trait_light_flame_projectors",
        "JAP_mio_trait_zaibatsu_production_capabilities_trait",
        "JAP_mio_trait_special_government_contracts_nissan_trait",
    ],
    "JAP_tokyo_automobile_industries_organization": [
        "generic_mio_trait_simplified_suspension",
        "generic_mio_trait_crew_ergonomics",
        "generic_mio_trait_standardized_components",
        "generic_mio_trait_reinforced_wheels",
        "generic_mio_trait_command_upgrades",
        "generic_mio_trait_improved_tooling",
        "generic_mio_trait_mass_production",
        "generic_mio_trait_defensive_equipment",
        "generic_mio_trait_long_barreled_guns",
        "generic_mio_trait_officer_support_car",
    ],
    "JAP_nagoya_arsenal_organization": [
        "generic_mio_trait_private_scientists_program",
        "generic_mio_trait_private_tenders",
        "generic_mio_trait_material_recycling",
        "generic_mio_trait_high_quality_material_blend",
        "generic_mio_trait_mass_production",
        "generic_mio_trait_efficient_scale_up",
        "generic_mio_trait_small_sidearms",
        "generic_mio_trait_light_mortar",
        "generic_mio_trait_pontoons",
        "generic_mio_trait_anti_tank_rifle",
        "JAP_mio_trait_military_arsenal_trait",
    ],
    "JAP_nippon_sharyo_organization": [
        "generic_mio_trait_joint_stock_scheme",
        "generic_rapid_production_upscaling",
        "generic_mio_trait_improved_axle_fitting",
        "generic_mio_trait_simplified_rail_carrier",
        "generic_mio_trait_ugly_ducklings",
        "generic_mio_trait_quick_design_turnarounds",
        "generic_mio_trait_train_production_at_scale",
        "generic_mio_trait_machine_assembly",
        "generic_mio_trait_material_improvements",
        "generic_mio_trait_additional_flak_wagons",
        "JAP_mio_trait_zaibatsu_production_capabilities_trait",
    ],
}

SHARED_FLAG_TRAITS = {
    "GER_mio_trait_hoesch_facilities",
    "GER_mio_trait_aerodynamic_research_insitute",
    "CZE_mio_trait_walter_co_german",
}

SUPPRESSED_NON_META_TRAITS = {
    "GER_mio_trait_hoesch_facilities",
    "GER_mio_trait_aerodynamic_research_insitute",
    "GER_mio_trait_hamburger_flugzeugbau",
    "GER_mio_trait_amerikabomber_learnings",
    "CZE_mio_trait_walter_co_german",
    "JAP_mio_trait_foreign_research_and_development_cooperation",
    "JAP_mio_trait_special_government_contracts_mitsubishi_trait",
    "JAP_mio_trait_strength_in_numbers",
    "JAP_mio_trait_unified_research_and_development",
}

# Traits defined only for CZE inside CZE_ceska_zbrojovka_uhersky_brod_organization; leave untouched for CZE AI.
CZE_ONLY_SKIP_TRAITS = {
    "CZE_mio_trait_export_models",
    "CZE_mio_trait_walter_co",
}


def find_matching_brace(text: str, open_pos: int) -> int:
    """Return index of '}' matching '{' at open_pos, ignoring # comments and quotes."""
    assert text[open_pos] == "{"
    n = len(text)
    i = open_pos + 1
    depth = 1
    in_quote = False
    while i < n and depth > 0:
        ch = text[i]
        if in_quote:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                in_quote = False
        elif ch == "#":
            nl = text.find("\n", i)
            i = n if nl == -1 else nl + 1
            continue
        elif ch == '"':
            in_quote = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise RuntimeError(f"Unclosed brace starting at {open_pos}")


def _skip_ws_and_comments(text: str, i: int, end: int) -> int:
    while i < end:
        ch = text[i]
        if ch.isspace():
            i += 1
        elif ch == "#":
            nl = text.find("\n", i)
            i = end if nl == -1 or nl >= end else nl + 1
        else:
            break
    return i


def _read_atom(text: str, i: int, end: int) -> tuple[str, int, int] | None:
    i = _skip_ws_and_comments(text, i, end)
    if i >= end:
        return None
    if text[i] == '"':
        j = i + 1
        while j < end:
            if text[j] == "\\" and j + 1 < end:
                j += 2
                continue
            if text[j] == '"':
                return text[i : j + 1], i, j + 1
            j += 1
        raise RuntimeError(f"Unclosed quote at {i}")
    m = re.match(r"[A-Za-z0-9_.:@\-]+", text[i:end])
    if not m:
        return None
    return m.group(0), i, i + m.end()


def scan_statements(
    text: str, start: int = 0, end: int | None = None
) -> list[tuple[str, int, int, int, bool]]:
    """Scan direct child key=value statements inside [start, end) ignoring comments and quotes.

    Returns list of (key, stmt_start, val_start, val_end, is_block).
    """
    if end is None:
        end = len(text)
    out: list[tuple[str, int, int, int, bool]] = []
    i = start
    while i < end:
        i = _skip_ws_and_comments(text, i, end)
        if i >= end:
            break
        if text[i] in "{}":
            i += 1
            continue
        atom = _read_atom(text, i, end)
        if atom is None:
            i += 1
            continue
        key, key_start, key_end = atom
        j = _skip_ws_and_comments(text, key_end, end)
        if j < end and text[j] == "=":
            k = _skip_ws_and_comments(text, j + 1, end)
            if k < end and text[k] == "{":
                close_pos = find_matching_brace(text, k)
                out.append((key, key_start, k, close_pos + 1, True))
                i = close_pos + 1
                continue
            val_atom = _read_atom(text, k, end)
            if val_atom is not None:
                _, v_start, v_end = val_atom
                out.append((key, key_start, v_start, v_end, False))
                i = v_end
                continue
        i = key_end
    return out


def _strip_comments(text: str) -> str:
    return re.sub(r"#.*", "", text)


def _get_merged_traits(
    org_name: str, all_orgs: dict[str, tuple[str, int, int]]
) -> dict[str, dict]:
    text, open_pos, close_pos = all_orgs[org_name]
    stmts = scan_statements(text, open_pos + 1, close_pos)

    traits: dict[str, dict] = {}
    for key, _s, v_start, v_end, is_blk in stmts:
        if key == "include" and not is_blk:
            inc_name = text[v_start:v_end].strip('"')
            traits.update(
                {k: dict(v) for k, v in _get_merged_traits(inc_name, all_orgs).items()}
            )
            break

    for key, _s, v_start, v_end, is_blk in stmts:
        if key in ("trait", "add_trait", "override_trait") and is_blk:
            sub = scan_statements(text, v_start + 1, v_end - 1)
            tok: str | None = None
            for sk, _ss, svs, sve, sblk in sub:
                if sk == "token" and not sblk:
                    tok = text[svs:sve].strip('"')
                    break
            if not tok:
                continue
            if key in ("trait", "add_trait"):
                info: dict = {
                    "all": [],
                    "any": [],
                    "parent": [],
                    "mex": [],
                    "vis": "",
                    "avail": "",
                }
            else:
                info = dict(
                    traits.get(
                        tok,
                        {
                            "all": [],
                            "any": [],
                            "parent": [],
                            "mex": [],
                            "vis": "",
                            "avail": "",
                        },
                    )
                )
            for sk, _ss, svs, sve, sblk in sub:
                if not sblk:
                    continue
                inner = _strip_comments(text[svs + 1 : sve - 1])
                if sk == "all_parents":
                    info["all"] = inner.split()
                elif sk == "any_parent":
                    info["any"] = inner.split()
                elif sk == "mutually_exclusive":
                    info["mex"] = inner.split()
                elif sk == "visible":
                    info["vis"] = " ".join(inner.split())
                elif sk == "available":
                    info["avail"] = " ".join(inner.split())
                elif sk == "parent":
                    pts_m = re.search(r"\btraits\s*=\s*\{([^}]*)\}", inner)
                    npn_m = re.search(r"\bnum_parents_needed\s*=\s*(\d+)", inner)
                    pts = pts_m.group(1).split() if pts_m else []
                    npn = int(npn_m.group(1)) if npn_m else 1
                    info["parent"] = [(pts, npn)]
            traits[tok] = info
        elif key == "remove_trait" and is_blk:
            for tok in _strip_comments(text[v_start + 1 : v_end - 1]).split():
                traits.pop(tok, None)

    return traits


def validate_mio_queues(game_dir: Path) -> dict[str, dict[str, dict]]:
    """Validate all 72 GER/ITA/JAP MIO queues against vanilla organization trees."""
    org_dir = game_dir / "common" / "military_industrial_organization" / "organizations"
    all_orgs: dict[str, tuple[str, int, int]] = {}
    for p in sorted(org_dir.glob("*.txt")):
        txt = p.read_text(encoding="utf-8-sig", errors="ignore")
        for key, _s, v_start, v_end, is_blk in scan_statements(txt):
            if is_blk:
                all_orgs[key] = (txt, v_start, v_end - 1)

    assert len(MIO_META_QUEUES) == 72, f"Expected 72 MIO queues, got {len(MIO_META_QUEUES)}"

    merged_by_org: dict[str, dict[str, dict]] = {}
    shared_flag_usage: dict[str, list[str]] = {tok: [] for tok in SHARED_FLAG_TRAITS}

    for org, queue in MIO_META_QUEUES.items():
        assert org in all_orgs, f"Unknown MIO organization {org}"
        traits = _get_merged_traits(org, all_orgs)
        merged_by_org[org] = traits

        unlocked: set[str] = set()
        for idx, tok in enumerate(queue):
            assert tok in traits, f"{org}[{idx}]: unknown trait {tok}"
            assert tok not in unlocked, f"{org}[{idx}]: duplicate trait {tok}"
            assert not tok.endswith("_no_mtg"), f"{org}[{idx}]: non-MTG trait {tok} queued"
            t = traits[tok]
            assert "original_tag = CZE" not in t["vis"], (
                f"{org}[{idx}]: CZE-only trait {tok} queued"
            )
            for parent_tok in t["all"]:
                assert parent_tok in unlocked, (
                    f"{org}[{idx}] {tok}: missing all_parent {parent_tok}"
                )
            if t["any"]:
                assert set(t["any"]) & unlocked, (
                    f"{org}[{idx}] {tok}: missing any_parent from {t['any']}"
                )
            for pts, npn in t["parent"]:
                assert len(set(pts) & unlocked) >= npn, (
                    f"{org}[{idx}] {tok}: needs {npn} parents from {pts}"
                )
            for mx in t["mex"]:
                assert mx not in unlocked, (
                    f"{org}[{idx}] {tok}: mutually_exclusive with {mx}"
                )
            for prev in unlocked:
                assert tok not in traits[prev]["mex"], (
                    f"{org}[{idx}] {tok}: reverse mutually_exclusive with {prev}"
                )
            if tok in shared_flag_usage:
                shared_flag_usage[tok].append(org)
            unlocked.add(tok)

    for tok, orgs in shared_flag_usage.items():
        assert len(orgs) <= 1, f"Shared-flag trait {tok} queued multiple times: {orgs}"

    return merged_by_org


def write_persisted_mio_queues(hoi4_docs: Path) -> Path:
    """Write human-loadable 'PvE Meta' MIO queue presets into session_persistence/mio_queues.txt."""
    out = hoi4_docs / "session_persistence" / "mio_queues.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        bak = out.with_suffix(".txt.bak")
        if not bak.exists():
            shutil.copy2(out, bak)

    lines = ["version=0"]
    for org, queue in MIO_META_QUEUES.items():
        lines.append(f"{org}={{")
        lines.append("\t{")
        lines.append('\t\tname="PvE Meta"')
        lines.append("\t\tqueued_trait={")
        for tok in queue:
            lines.append("\t\t\t{")
            lines.append(f'\t\t\t\ttrait="{tok}"')
            lines.append("\t\t\t}")
        lines.append("\t\t}")
        lines.append("\t}")
        lines.append("}")

    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def _compute_desired_weights(
    org: str, traits: dict[str, dict]
) -> dict[str, int]:
    queue = MIO_META_QUEUES[org]
    queue_pos = {tok: idx for idx, tok in enumerate(queue)}

    queued_mex: set[str] = set()
    for tok in queue:
        queued_mex.update(traits[tok]["mex"])
    for tok, info in traits.items():
        if any(qt in info["mex"] for qt in queue_pos):
            queued_mex.add(tok)

    weights: dict[str, int] = {}
    for tok in traits:
        if org == "CZE_ceska_zbrojovka_uhersky_brod_organization" and tok in CZE_ONLY_SKIP_TRAITS:
            continue
        if org.startswith("JAP_") and tok.startswith("PHI_mio_trait_"):
            continue
        if tok in queue_pos:
            weights[tok] = 500 - queue_pos[tok] * 10
        elif tok in queued_mex or tok in SUPPRESSED_NON_META_TRAITS:
            weights[tok] = 0
        else:
            weights[tok] = 1
    return weights


def _patch_single_org_block(
    org_body: str, org_name: str, traits: dict[str, dict]
) -> str:
    desired = _compute_desired_weights(org_name, traits)
    stmts = scan_statements(org_body)
    handled: set[str] = set()
    edits: list[tuple[int, int, str]] = []

    for key, _s, v_start, v_end, is_blk in stmts:
        if key not in ("trait", "add_trait", "override_trait") or not is_blk:
            continue
        sub = scan_statements(org_body, v_start + 1, v_end - 1)
        tok: str | None = None
        ai_span: tuple[int, int] | None = None
        for sk, ss, _svs, sve, sblk in sub:
            if sk == "token" and not sblk:
                tok = org_body[_svs:sve].strip('"')
            elif sk == "ai_will_do" and sblk:
                ai_span = (ss, sve)
        if not tok or tok not in desired or tok in handled:
            continue
        w = desired[tok]
        if ai_span is not None:
            edits.append((ai_span[0], ai_span[1], f"ai_will_do = {{\n\t\t\tbase = {w}\n\t\t}}"))
        else:
            insert_pos = v_end - 1
            edits.append((insert_pos, insert_pos, f"\n\t\tai_will_do = {{\n\t\t\tbase = {w}\n\t\t}}\n\t"))
        handled.add(tok)

    # Apply edits from back to front so offsets remain valid
    result = org_body
    for start, end, repl in sorted(edits, key=lambda e: e[0], reverse=True):
        result = result[:start] + repl + result[end:]

    missing_overrides: list[str] = []
    for tok, w in desired.items():
        if tok in handled:
            continue
        missing_overrides.append(
            f"\toverride_trait = {{\n"
            f"\t\ttoken = {tok}\n"
            f"\t\tai_will_do = {{\n"
            f"\t\t\tbase = {w}\n"
            f"\t\t}}\n"
            f"\t}}"
        )

    if missing_overrides:
        result = result.rstrip() + "\n\n" + "\n".join(missing_overrides) + "\n"
    return result


def write_patched_mio_organizations(
    game_dir: Path,
    mod_dir: Path,
    merged_by_org: dict[str, dict[str, dict]],
) -> int:
    """Patch GER, ITA, and German-accessible CZE MIO ai_will_do weights for Day-1 AI queuing."""
    src_dir = game_dir / "common" / "military_industrial_organization" / "organizations"
    dst_dir = mod_dir / "common" / "military_industrial_organization" / "organizations"
    dst_dir.mkdir(parents=True, exist_ok=True)

    patched_count = 0
    for fn in ("GER_organization.txt", "ITA_organization.txt", "JAP_organization.txt", "CZE_organization.txt"):
        txt = (src_dir / fn).read_text(encoding="utf-8-sig", errors="ignore")
        stmts = scan_statements(txt)
        edits: list[tuple[int, int, str]] = []
        for org_name, _s, v_start, v_end, is_blk in stmts:
            if not is_blk or org_name not in MIO_META_QUEUES:
                continue
            inner = txt[v_start + 1 : v_end - 1]
            patched_inner = _patch_single_org_block(inner, org_name, merged_by_org[org_name])
            edits.append((v_start + 1, v_end - 1, patched_inner))
            patched_count += 1

        out_txt = txt
        for start, end, repl in sorted(edits, key=lambda e: e[0], reverse=True):
            out_txt = out_txt[:start] + repl + out_txt[end:]
        (dst_dir / fn).write_text(out_txt, encoding="utf-8")

    return patched_count
