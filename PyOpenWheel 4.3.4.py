import copy
import json
import math
import os
import random
import shutil
import sys
from contextlib import redirect_stdout
from datetime import datetime

sys.dont_write_bytecode = True

import numpy as np

from CONFIG import CAL, PHY, REG

# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
CIRCUIT = "GBR" # Options: 3-letter circuit code (e.g. GBR, BRH, IMO, MUG, POR, JER, NOR, LMS, BEL...)
STINT = "Weekend" # Run Options: Free Practice, Qualifying, Race, Weekend. # Data Options: Circuit Info, Competition Info, Grid Info.
SURFACE = "Authentic" # Options:  Authentic, Dry, Wet, Extreme Wet.
LOG_OUTPUT,TELEMETRY_OUTPUT,SAFETY_OUTPUT = True,True,False # Options: True, False.
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
_V_CONV = PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER
_GF = PHY.GF
_MIN_V = PHY.MIN_VELOCITY_SENSE
_REF_RAKE = CAL.AERO.REF_RAKE
_RAKE_SENSE = CAL.AERO.RAKE_SENSE
_MIN_RAKE_EFF = CAL.AERO.MIN_RAKE_EFF
_BAL_RAKE_SENSE = CAL.AERO.BAL_RAKE_SENSE
_BAL_WING_SENSE = CAL.AERO.BAL_WING_SENSE
_MIN_FRONT_SHARE = CAL.AERO.MIN_FRONT_SHARE
_MAX_FRONT_SHARE = CAL.AERO.MAX_FRONT_SHARE
_BROKEN_FW_EXP = CAL.AERO.BROKEN_FW_EXP
_RW_FW_DEP = CAL.AERO.RW_FW_DEP
_FLOOR_FW_DEP = CAL.AERO.FLOOR_FW_DEP
_PORP_CYCLE = CAL.AERO.PORP_CYCLE
_PORP_STALL_BASE = CAL.AERO.PORP_STALL_BASE
_PORP_STALL_AMP = CAL.AERO.PORP_STALL_AMP
_BW_FRONT_CD = CAL.AERO.BW_FRONT_CD
_BW_REAR_CD = CAL.AERO.BW_REAR_CD
_INDUCED_DRAG = CAL.AERO.INDUCED_DRAG
_MAX_LEN = REG.CHASSIS.LENGTH_RANGE[1]
_SKID_BLOCK = REG.CHASSIS.SKID_BLOCK
_TQ_PEAK_MULT = CAL.POWERTRAIN.TQ_PEAK_RPM_MULT
_TQ_BASE_MULT = CAL.POWERTRAIN.TQ_BASE_MULT
_TQ_QUAD_MULT = CAL.POWERTRAIN.TQ_QUAD_MULT
_TQ_DROP_RATE = CAL.POWERTRAIN.TQ_DROP_RATE
_TQ_DROP_EXP = CAL.POWERTRAIN.TQ_DROP_EXP
_ENG_LOSS_BASE = CAL.POWERTRAIN.ENG_LOSS_BASE
_ENG_LOSS_SCALE = CAL.POWERTRAIN.ENG_LOSS_SCALE
_DT_INERTIA = CAL.POWERTRAIN.DRIVETRAIN_INERTIA
_SM0,_SM1,_SM2,_SM3 = REG.BRAKE.STEEL_MILESTONES
_S1B,_S1S = CAL.BRAKE.STAGE1_BASE,CAL.BRAKE.STAGE1_SLOPE
_S2B,_S2S = CAL.BRAKE.STAGE2_BASE,CAL.BRAKE.STAGE2_SLOPE
_S3B,_S3S = CAL.BRAKE.STAGE3_BASE,CAL.BRAKE.STAGE3_SLOPE
_S4B,_S4S = CAL.BRAKE.STAGE4_BASE,CAL.BRAKE.STAGE4_SLOPE
_FB,_FS,_FF = CAL.BRAKE.FADE_BASE,CAL.BRAKE.FADE_SLOPE,CAL.BRAKE.FADE_FLOOR
_WLB,_WLS = CAL.BRAKE.WEAR_LOSS_BASE,CAL.BRAKE.WEAR_LOSS_SCALE
_B_PREHEAT = CAL.BRAKE.PREHEAT_TEMP
_B_HEAT_GEN = CAL.BRAKE.HEAT_GEN
_B_CONV_COOL = CAL.BRAKE.CONVECTIVE_COOLING
_T_WEAR_MULT = CAL.TIRE.WEAR_MULT
_T_WEAR_EXP = CAL.TIRE.WEAR_PEN_EXP
_T_WEAR_SCALE = CAL.TIRE.WEAR_PEN_SCALE
_T_OPT_LO,_T_OPT_HI = CAL.TIRE.OPT_WINDOW
_T_THERM_PEN = CAL.TIRE.THERMAL_VAR_PEN
_T_THERM_MIN = CAL.TIRE.THERMAL_MIN_MULT
_T_SLICK_EXP = CAL.TIRE.SLICK_WET_EXP
_T_SLICK_SCALE = CAL.TIRE.SLICK_WET_SCALE
_T_SLICK_MIN = CAL.TIRE.SLICK_WET_GRIP_MIN
_T_INTER_DRY = CAL.TIRE.INTER_DRY_GRIP
_T_INTER_MIN = CAL.TIRE.INTER_GRIP_MIN
_T_WET_DRY = CAL.TIRE.WET_DRY_GRIP
_T_WET_VAR = CAL.TIRE.WET_VAR_SCALE
_T_WET_MIN = CAL.TIRE.WET_GRIP_MIN
_DRY_LABELS = REG.TIRE.DRY_LABELS
_W_MEAN_WET = CAL.WEATHER.MEAN_WET
_W_MEAN_EXT = CAL.WEATHER.MEAN_EXTREME_WET
_DRY_THRESH = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/CAL.WEATHER.DRY_THRESH_DIV
_WET_HALF = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/2.0
_K_FLOOR = CAL.TIRE.KINETIC_FLOOR
_K_RANGE = CAL.TIRE.KINETIC_RANGE
_T_CLIFF_START = CAL.TIRE.WEAR_CLIFF_START
_T_PRE_CLIFF = CAL.TIRE.WEAR_PRE_CLIFF_SLOPE
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
DNF_list_engine = [
    "Engine (Fuel Pump Failure)",
    "Engine (Fuel Vapor Lock)",
    "Engine (Fuel Injection System Failure)",
    "Engine (Throttle Linkage Stuck)",
    "Engine (Ignition System Failure)",
    "Engine (Distributor Rotor Failure)",
    "Engine (Spark Plug Misfire & Seizure)",
    "Engine (Water Pump Bearing Failure)",
    "Engine (Severe Water Overheating)",
    "Engine (Oil Radiator Puncture)",
    "Engine (Severe Oil Leak)",
    "Engine (Oil Pressure Loss)",
    "Engine (Camshaft Drive Failure)",
    "Engine (Valve Timing Gear Failure)",
    "Engine (Valve Spring Failure)",
    "Engine (Blown Head Gasket)",
    "Engine (Exhaust Manifold Crack)",
    "Engine (Piston Ring Failure)",
    "Engine (Connecting Rod Failure)",
    "Engine (Crankshaft Breakage)",
    "Engine (Cylinder Block Crack)",
    "Engine (Crankcase Explosion)",
    "Engine (Complete Terminal Seizure)"
]
DNF_list_transmission = [
    "Transmission (Clutch Slave Cylinder Failure)",
    "Transmission (Clutch Plate Seizure)",
    "Transmission (Flywheel Bolt Sheared)",
    "Transmission (Gear Linkage Disconnected)",
    "Transmission (Selector Fork Breakage)",
    "Transmission (Synchromesh Hub Failure)",
    "Transmission (Dog Ring Shattered)",
    "Transmission (2nd Gear Stripped)",
    "Transmission (3rd Gear Stripped)",
    "Transmission (4th Gear Stripped)",
    "Transmission (Input Shaft Failure)",
    "Transmission (Lay-shaft Bearing Failure)",
    "Transmission (Thrust Bearing Failure)",
    "Transmission (Crown Wheel & Pinion Failure)",
    "Transmission (Differential Seizure)",
    "Transmission (Half-shaft Breakage)",
    "Transmission (Universal Joint Sheared)",
    "Transmission (Driveshaft CV Joint Failure)",
    "Transmission (Drive-peg Sheared)",
    "Transmission (Gearbox Oil Loss)",
    "Transmission (Severe Gearbox Overheating)",
    "Transmission (Gearbox Casing Crack)",
    "Transmission (Complete Gearbox Jam)"
]
DNF_list_brakes = [
    "Brakes (Brake Pedal Pivot Failure)",
    "Brakes (Master Cylinder Failure)",
    "Brakes (Proportioning Valve Failure)",
    "Brakes (Brake Balance Bar Failure)",
    "Brakes (Brake Line Leak)",
    "Brakes (Hydraulic Pipe Burst)",
    "Brakes (Brake Fluid Leakage To Wheel)",
    "Brakes (Brake Fluid Boiling)",
    "Brakes (Complete Hydraulic Pressure Loss)",
    "Brakes (Brake Duct Debris Blockage)",
    "Brakes (Caliper Mounting Bolt Sheared)",
    "Brakes (Caliper Piston Jammed)",
    "Brakes (Front Caliper Seizure)",
    "Brakes (Rear Caliper Seizure)",
    "Brakes (Pad Backing Plate Sheared)",
    "Brakes (Severe Pad Glazing)",
    "Brakes (Severe Brake Fade & Pad Loss)",
    "Brakes (Disc Warping & Vibration)",
    "Brakes (Front Disc Crack)",
    "Brakes (Rear Disc Crack)",
    "Brakes (Steel Disc Shattered)",
    "Brakes (Overheated Disc Explosion)",
    "Brakes (Complete Terminal Brake Loss)"
]
DNF_list_car = [
    "Chassis (Steering Column Failure)",
    "Chassis (Steering Rack Jammed)",
    "Chassis (Steering Tie-rod Sheared)",
    "Chassis (Track Rod End Failure)",
    "Chassis (Front Wishbone Breakage)",
    "Chassis (Front Upright Failure)",
    "Chassis (Rear Suspension Link Failure)",
    "Chassis (Rear Upright Failure)",
    "Chassis (Rocker Arm Breakage)",
    "Chassis (Radius Rod Sheared)",
    "Chassis (Suspension Pick-up Point Failure)",
    "Chassis (Spring Coil Breakage)",
    "Chassis (Damper Shaft Sheared)",
    "Chassis (Anti-roll Bar Breakage)",
    "Chassis (Wheel Bearing Seizure)",
    "Chassis (Wheel Nut Thread Failure)",
    "Chassis (Wheel Rim Shattered)",
    "Chassis (Ground Effect Skirt Damage)",
    "Chassis (Porpoising Vibration Fatigue)",
    "Chassis (Severe Bottoming Out Damage)",
    "Chassis (Sub-frame Mounting Crack)",
    "Chassis (Monocoque Stress Crack)",
    "Chassis (Complete Structural Collapse)"
]
weather_report_dry = [
    "🌵 Pitwall: Radio check. Track is clear and dry.",
    "🌵 Pitwall: Radio check. Clear skies. We are happy with the setup. Head down, consistency is key here.",
    "🌵 Pitwall: Radio check. No weather threats. Brakes and temps look good. Push where you can.",
    "🌵 Pitwall: Radio check. Dry conditions confirmed for the whole session. Stick to the delta.",
    "🌵 Pitwall: Radio check. Zero risk of rain. Track temps are optimal. Focus on apex speeds and tire management.",
    "🌵 Pitwall: Radio check. Track is perfectly dry. We need solid push laps. Go.",
    "🌵 Pitwall: Radio check. Bone dry. You have the track to yourself. Execute the run plan."
]
weather_report_wet = [
    "💧 Pitwall: Radio check. Conditions are tricky but stable. Find the grip off the racing line.",
    "💧 Pitwall: Radio check. Constant rain. Focus on smooth inputs. Don't spike the throttle.",
    "💧 Pitwall: Radio check. Consistent rain. Track is greasy.",
    "💧 Pitwall: Radio check. Wet conditions stable. Keep the minimum speeds up, trust the downforce.",
    "💧 Pitwall: Radio check. Rain intensity is holding. Watch the traction zones.",
    "💧 Pitwall: Radio check. Track is wet. Stay off the curbs, they are lethal right now.",
    "💧 Pitwall: Radio check. Wet track. Temps are dropping slightly, lean on the fronts to generate heat."
]
weather_report_extreme_wet = [
    "💧 Pitwall: Radio check. Track is extremely wet.",
    "💧 Pitwall: Radio check. Heavy rain. Visibility is poor. Give us feedback on the puddles.",
    "💧 Pitwall: Radio check. Track is flooded. Drive to the grip limit, do not take any risks.",
    "💧 Pitwall: Radio check. Aquaplaning risk is high. Keep it on the island. Survival mode, mate.",
    "💧 Pitwall: Radio check. Torrential conditions. Watch for rivers crossing the braking zones. Bring it home safely.",
    "💧 Pitwall: Radio check. Massive standing water. Use a higher gear for traction. Keep the car in one piece.",
    "💧 Pitwall: Radio check. Red flag conditions but we are still green. Stay away from the white lines. Just survive."
]
weather_report_authentic_wet = [
    "❓ Pitwall: Radio check. Damp track, but the sun is out. Hunt for the wet patches on the straights to save the treads.",
    "❓ Pitwall: Radio check. Track is wet. Radar shows no further rain. Look for the dry line forming off Turn 1.",
    "❓ Pitwall: Radio check. Wet start, but it's clearing up. Manage the slip, we're boxing for slicks soon.",
    "❓ Pitwall: Radio check. Keep the wets cool. We expect the track to dry rapidly in the next laps.",
    "❓ Pitwall: Radio check. Conditions are improving. Tell us when the crossover point is for slicks.",
    "❓ Pitwall: Radio check. Track is drying. Don't cook the rears. We need these tires to last until the slick window.",
    "❓ Pitwall: Radio check. Rain has stopped. Grip will increase lap by lap. Start shifting your braking points."
]
weather_report_authentic_dry = [
    "❓ Pitwall: Radio check. Track is dry for the rollout, but radar shows a heavy cell hitting us mid-stint. Maximize the early laps.",
    "❓ Pitwall: Radio check. Slicks are good for now, but rain is not far away. Keep pushing.",
    "❓ Pitwall: Radio check. Track is green, but weather is closing in. Keep the rears alive for when it gets greasy.",
    "❓ Pitwall: Radio check. Radar shows heavy rain towards the end of the stint. Maximize this dry window. Mode Push.",
    "❓ Pitwall: Radio check. Dry conditions, but rain is imminent. Keep the temps up, it's going to get tricky.",
    "❓ Pitwall: Radio check. We see the clouds. Pace is good on the slicks. Tell us when you need the inters.",
    "❓ Pitwall: Radio check. Dry for now. Drops reported at the hairpin. We need to extend this stint before the crossover."
]
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
MON_MAP = [
    ["Straight",400,"Start"], # Straight: Type / Distance / Name
    ["Corner",90,25,"Sainte Dévote"], # Corner: Type / Angle / Radius / Name
    ["Straight",430,"Beau Rivage"],
    ["Corner",45,120,"Massenet"],
    ["Straight",40,"Run to Casino"],
    ["Corner",80,40,"Casino Square"],
    ["Straight",90,"Run to Mirabeau"],
    ["Corner",90,20,"Mirabeau Haute"],
    ["Straight",40,"Run to Hairpin"],
    ["Corner",180,8,"Fairmont Hairpin"],
    ["Straight",40,"Run to Mirabeau Bas"],
    ["Corner",85,22,"Mirabeau Bas"],
    ["Straight",40,"Run to Portier"],
    ["Corner",90,25,"Portier"],
    ["Straight",760,"The Tunnel"],
    ["Corner",90,20,"Nouvelle Chicane Entry"],
    ["Straight",20,"Chicane Mid"],
    ["Corner",90,25,"Nouvelle Chicane Exit"],
    ["Straight",230,"Run to Tabac"],
    ["Corner",50,55,"Tabac"],
    ["Straight",70,"Run to Swimming Pool"],
    ["Corner",60,65,"Louis Chiron Entry"],
    ["Straight",20,"Louis Chiron Mid"],
    ["Corner",60,70,"Louis Chiron Exit"],
    ["Straight",110,"Run to Piscine"],
    ["Corner",80,35,"Piscine Entry"],
    ["Straight",20,"Piscine Mid"],
    ["Corner",85,30,"Piscine Exit"],
    ["Straight",140,"Run to Rascasse"],
    ["Corner",135,15,"La Rascasse"],
    ["Straight",40,"Run to Anthony Noghès"],
    ["Corner",90,20,"Anthony Noghès"],
    ["Straight",109,"Finish"]]
ESP_MAP = [
    ["Straight",700,"Start"],
    ["Corner",85,45,"Elf Entry"],
    ["Straight",20,"Elf Mid"],
    ["Corner",70,55,"Elf Exit"],
    ["Straight",125,"Run to Renault"],
    ["Corner",140,140,"Renault"],
    ["Straight",170,"Run to Repsol"],
    ["Corner",100,60,"Repsol"],
    ["Straight",125,"Run to Seat"],
    ["Corner",110,35,"Seat"],
    ["Straight",230,"Run to Turn 6"],
    ["Corner",25,300,"Turn 6"],
    ["Straight",70,"Run to TV3"],
    ["Corner",60,65,"TV3 Entry"],
    ["Straight",20,"TV3 Mid"],
    ["Corner",50,75,"TV3 Exit"],
    ["Straight",140,"Run to Campsa"],
    ["Corner",75,130,"Campsa"],
    ["Straight",700,"Back Straight"],
    ["Corner",130,22,"La Caixa Hairpin"],
    ["Straight",70,"Run to Turn 11"],
    ["Corner",45,90,"Turn 11"],
    ["Straight",140,"Run to Banc Sabadell"],
    ["Corner",120,50,"Banc Sabadell"],
    ["Straight",70,"Run to Turn 13"],
    ["Corner",90,35,"Europcar"],
    ["Straight",40,"Run to RACC Chicane"],
    ["Corner",80,18,"RACC Chicane Entry"],
    ["Straight",20,"Chicane Mid"],
    ["Corner",85,20,"RACC Chicane Exit"],
    ["Straight",40,"Run to New Catalunya"],
    ["Corner",80,50,"New Catalunya"],
    ["Straight",490,"Finish"]]
USA_MAP = [
    ["Straight",490,"Start"],
    ["Corner",130,22,"Big Red"],
    ["Straight",140,"Run to Turn 2"],
    ["Corner",45,150,"Turn 2"],
    ["Straight",70,"Run to Esses"],
    ["Corner",60,110,"Esses 1"],
    ["Straight",20,"Esses 1-2 Mid"],
    ["Corner",65,100,"Esses 2"],
    ["Straight",20,"Esses 2-3 Mid"],
    ["Corner",70,90,"Esses 3"],
    ["Straight",20,"Esses 3-4 Mid"],
    ["Corner",75,80,"Esses 4"],
    ["Straight",20,"Esses 4-5 Mid"],
    ["Corner",60,90,"Esses 5"],
    ["Straight",40,"Run to Turn 8"],
    ["Corner",55,85,"Turn 8"],
    ["Straight",40,"Run to Turn 9"],
    ["Corner",60,95,"Turn 9"],
    ["Straight",140,"Run to Turn 10"],
    ["Corner",35,220,"Turn 10"],
    ["Straight",170,"Run to Hairpin"],
    ["Corner",145,16,"Hairpin"],
    ["Straight",1640,"Back Straight"],
    ["Corner",120,22,"Turn 12"],
    ["Straight",140,"Stadium Entry"],
    ["Corner",80,45,"Turn 13"],
    ["Straight",40,"Run to Turn 14"],
    ["Corner",80,40,"Turn 14"],
    ["Straight",40,"Run to Turn 15"],
    ["Corner",110,30,"Turn 15"],
    ["Straight",140,"Run to Carousel"],
    ["Corner",50,110,"Turn 16"],
    ["Straight",20,"Carousel Mid 1"],
    ["Corner",90,100,"Carousel"],
    ["Straight",20,"Carousel Mid 2"],
    ["Corner",90,95,"Turn 18"],
    ["Straight",90,"Run to Turn 19"],
    ["Corner",75,85,"Turn 19"],
    ["Straight",140,"Run to Turn 20"],
    ["Corner",95,35,"Turn 20"],
    ["Straight",219,"Finish"]]
CAN_MAP = [
    ["Straight",370,"Start"],
    ["Corner",60,65,"Senna S Entry"],
    ["Straight",25,"Senna S Mid"],
    ["Corner",140,22,"Senna S Hairpin"],
    ["Straight",430,"Run to Chicane 1"],
    ["Corner",65,55,"Chicane 1 Entry"],
    ["Straight",25,"Chicane 1 Mid"],
    ["Corner",60,60,"Chicane 1 Exit"],
    ["Straight",540,"Run to Turn 5"],
    ["Corner",45,120,"Turn 5"],
    ["Straight",25,"Run to Chicane 2"],
    ["Corner",75,45,"Chicane 2 Entry"],
    ["Straight",25,"Chicane 2 Mid"],
    ["Corner",70,50,"Chicane 2 Exit"],
    ["Straight",500,"Run to Turn 8"],
    ["Corner",80,45,"Chicane 3 Entry"],
    ["Straight",25,"Chicane 3 Mid"],
    ["Corner",85,40,"Chicane 3 Exit"],
    ["Straight",270,"Run to Hairpin"],
    ["Corner",180,14,"L'Epingle Hairpin"],
    ["Straight",1099,"Droit du Casino"],
    ["Corner",80,38,"Wall of Champions Entry"],
    ["Straight",25,"Chicane 4 Mid"],
    ["Corner",85,35,"Wall of Champions Exit"],
    ["Straight",270,"Finish"]]
MEX_MAP = [
    ["Straight",834,"Start"],
    ["Corner",90,25,"Turn 1"],
    ["Straight",25,"T1-T2 Mid"],
    ["Corner",45,55,"Turn 2"],
    ["Straight",25,"T2-T3 Mid"],
    ["Corner",50,60,"Turn 3"],
    ["Straight",710,"Run to Turn 4"],
    ["Corner",90,30,"Turn 4"],
    ["Straight",25,"T4-T5 Mid"],
    ["Corner",60,65,"Turn 5"],
    ["Straight",170,"Run to Turn 6"],
    ["Corner",135,18,"Hairpin"],
    ["Straight",140,"Run to Esses"],
    ["Corner",40,140,"Esses Entry"],
    ["Straight",25,"Esses 7-8 Mid"],
    ["Corner",50,130,"Turn 8"],
    ["Straight",25,"Esses 8-9 Mid"],
    ["Corner",55,120,"Turn 9"],
    ["Straight",25,"Esses 9-10 Mid"],
    ["Corner",60,110,"Turn 10"],
    ["Straight",25,"Esses 10-11 Mid"],
    ["Corner",45,125,"Esses Exit"],
    ["Straight",340,"Back Straight"],
    ["Corner",90,25,"Stadium Entry"],
    ["Straight",40,"Run to Foro Sol"],
    ["Corner",90,20,"Foro Sol Entry"],
    ["Straight",40,"Foro Sol Mid 1"],
    ["Corner",85,18,"Turn 14"],
    ["Straight",25,"Foro Sol Mid 2"],
    ["Corner",85,18,"Foro Sol Exit"],
    ["Straight",140,"Run to Peraltada"],
    ["Corner",75,55,"Peraltada Entry"],
    ["Straight",25,"Peraltada Mid"],
    ["Corner",85,65,"Nigel Mansell"],
    ["Straight",540,"Finish"]]
BRA_MAP = [
    ["Straight",376,"Start"],
    ["Corner",90,25,"S do Senna Entry"],
    ["Straight",25,"Senna S Mid"],
    ["Corner",85,35,"S do Senna Exit"],
    ["Straight",70,"Run to Curva do Sol"],
    ["Corner",110,110,"Curva do Sol"],
    ["Straight",780,"Back Straight"],
    ["Corner",90,45,"Descida do Lago Entry"],
    ["Straight",25,"Descida do Lago Mid"],
    ["Corner",45,80,"Descida do Lago Exit"],
    ["Straight",270,"Run to Ferradura"],
    ["Corner",70,60,"Ferradura Entry"],
    ["Straight",25,"Ferradura Mid"],
    ["Corner",50,75,"Ferradura Exit"],
    ["Straight",170,"Run to Laranjinha"],
    ["Corner",80,50,"Laranjinha"],
    ["Straight",40,"Run to Pinheirinho"],
    ["Corner",135,20,"Pinheirinho"],
    ["Straight",100,"Run to Bico de Pato"],
    ["Corner",145,15,"Bico de Pato"],
    ["Straight",140,"Run to Mergulhão"],
    ["Corner",45,130,"Mergulhão"],
    ["Straight",110,"Run to Junção"],
    ["Corner",95,30,"Junção"],
    ["Straight",140,"Subida dos Boxes Approach"],
    ["Corner",35,250,"Subida dos Boxes"],
    ["Straight",140,"Subida dos Boxes Mid"],
    ["Corner",30,300,"Arquibancadas"],
    ["Straight",707,"Finish"]]
GBR_MAP = [
    ["Straight",434,"Start"],
    ["Corner",45,180,"Abbey"],
    ["Straight",40,"Farm Approach"],
    ["Corner",35,200,"Farm Curve"],
    ["Straight",170,"Run to Village"],
    ["Corner",85,45,"Village"],
    ["Straight",40,"Village-Loop Mid"],
    ["Corner",140,25,"The Loop"],
    ["Straight",40,"Loop-Aintree Mid"],
    ["Corner",50,80,"Aintree"],
    ["Straight",830,"Wellington Straight"],
    ["Corner",100,55,"Brooklands"],
    ["Straight",40,"Brooklands-Luffield Mid"],
    ["Corner",160,35,"Luffield"],
    ["Straight",40,"Luffield-Woodcote Mid"],
    ["Corner",40,160,"Woodcote"],
    ["Straight",610,"National Straight"],
    ["Corner",75,140,"Copse"],
    ["Straight",230,"Run to Maggots"],
    ["Corner",40,180,"Maggots Entry"],
    ["Straight",30,"Maggots Mid"],
    ["Corner",50,150,"Maggots Crest"],
    ["Straight",30,"Becketts Approach"],
    ["Corner",65,95,"Becketts Entry"],
    ["Straight",30,"Becketts Mid"],
    ["Corner",70,85,"Becketts Exit"],
    ["Straight",30,"Run to Chapel"],
    ["Corner",45,160,"Chapel"],
    ["Straight",760,"Hangar Straight"],
    ["Corner",85,110,"Stowe"],
    ["Straight",310,"Run to Vale"],
    ["Corner",110,35,"Vale"],
    ["Straight",30,"Vale-Club Mid"],
    ["Corner",100,65,"Club"],
    ["Straight",309,"Finish"]]
NET_MAP = [
    ["Straight",276,"Start"],
    ["Corner",180,22,"Tarzanbocht"],
    ["Straight",140,"Run to Gerarddijk"],
    ["Corner",45,110,"Gerarddijkbocht"],
    ["Straight",40,"Gerarddijk-Hugenholtz Mid"],
    ["Corner",140,28,"Hugenholtzbocht"],
    ["Straight",230,"Hunserug Crest"],
    ["Corner",35,200,"Hunserug"],
    ["Straight",70,"Run to Slotemaker"],
    ["Corner",40,160,"Rob Slotemakerbocht"],
    ["Straight",140,"Approach to Scheivlak"],
    ["Corner",80,105,"Scheivlak"],
    ["Straight",230,"Run to Mastersbocht"],
    ["Corner",65,80,"Mastersbocht"],
    ["Straight",70,"Run to Turn 8"],
    ["Corner",60,75,"Turn 8"],
    ["Straight",230,"Run to Turn 9"],
    ["Corner",70,65,"Turn 9"],
    ["Straight",40,"T9-T10 Mid"],
    ["Corner",80,55,"CM.com Bocht"],
    ["Straight",640,"Back Straight"],
    ["Corner",90,22,"Hans Ernst Chicane Entry"],
    ["Straight",25,"Hans Ernst Chicane Mid"],
    ["Corner",85,25,"Hans Ernst Chicane Exit"],
    ["Straight",170,"Run to Kumho"],
    ["Corner",95,50,"Kumhobocht"],
    ["Straight",70,"Run to Luyendijk"],
    ["Corner",110,210,"Arie Luyendijkbocht"],
    ["Straight",400,"Finish"]]
BEL_MAP = [
    ["Straight",430,"Start"],
    ["Corner",180,15,"La Source"],
    ["Straight",2300,"Eau Rouge to Kemmel"],
    ["Corner",90,60,"Les Combes Entry"],
    ["Straight",20,"Les Combes Mid"],
    ["Corner",95,55,"Les Combes Exit"],
    ["Straight",20,"Run to Malmedy"],
    ["Corner",80,50,"Malmedy"],
    ["Straight",100,"Post-Malmedy"],
    ["Corner",180,45,"Bruxelles"],
    ["Straight",20,"Run to Speaker's"],
    ["Corner",90,65,"Speaker's"],
    ["Straight",500,"Post-Speaker's"],
    ["Corner",80,190,"Pouhon Entry"],
    ["Straight",40,"Pouhon Mid"],
    ["Corner",80,190,"Pouhon Exit"],
    ["Straight",300,"Post-Pouhon"],
    ["Corner",90,75,"Fagnes Entry"],
    ["Straight",20,"Fagnes Mid"],
    ["Corner",90,80,"Fagnes Exit"],
    ["Straight",20,"Run to Stavelot"],
    ["Corner",85,95,"Stavelot"],
    ["Straight",20,"Run to Paul Frère"],
    ["Corner",45,160,"Paul Frère"],
    ["Straight",1400,"Blanchimont"],
    ["Corner",90,20,"Bus-stop Entry"],
    ["Straight",20,"Bus-stop Mid"],
    ["Corner",90,20,"Bus-stop Exit"],
    ["Straight",145,"Finish"]]
FRA_MAP = [
    ["Straight",540,"Start"],
    ["Corner",85,45,"S de la Verrerie Entry"],
    ["Straight",40,"Verrerie Mid"],
    ["Corner",70,50,"S de la Verrerie Exit"],
    ["Straight",370,"Run to Hotel"],
    ["Corner",80,55,"Virage de l'Hôtel"],
    ["Straight",70,"Run to Camp"],
    ["Corner",75,45,"Virage du Camp"],
    ["Straight",230,"Run to Turn 5"],
    ["Corner",60,80,"Turn 5"],
    ["Straight",140,"Run to Sainte Baume"],
    ["Corner",65,70,"Sainte Baume Entry"],
    ["Straight",30,"Sainte Baume Mid"],
    ["Corner",50,85,"Sainte Baume Exit"],
    ["Straight",940,"Mistral Straight I"],
    ["Corner",90,30,"Chicane Nord Entry"],
    ["Straight",40,"Chicane Nord Mid"],
    ["Corner",85,35,"Chicane Nord Exit"],
    ["Straight",1040,"Mistral Straight II"],
    ["Corner",40,300,"Virage de Signes"],
    ["Straight",230,"Run to Beausset"],
    ["Corner",150,75,"Double Droite du Beausset"],
    ["Straight",140,"Run to Bendor"],
    ["Corner",90,40,"Virage de Bendor"],
    ["Straight",170,"Run to Garlaban"],
    ["Corner",70,60,"Courbe du Garlaban"],
    ["Straight",90,"Run to Lac"],
    ["Corner",90,30,"Virage du Lac"],
    ["Straight",40,"Run to Virage du Pont"],
    ["Corner",100,25,"Virage du Pont"],
    ["Straight",500,"Finish"]]
GER_MAP = [
    ["Straight",430,"Start"],
    ["Corner",100,85,"Nordkurve"],
    ["Straight",300,"Run to Einfahrt Parabolika"],
    ["Corner",75,50,"Einfahrt Parabolika"],
    ["Straight",1400,"Parabolika Main Straight"],
    ["Corner",180,10,"Spitzkehre Hairpin"],
    ["Straight",470,"Run to Mercedes-Tribüne"],
    ["Corner",90,45,"Mercedes-Tribüne Entry"],
    ["Straight",40,"Mercedes Mid"],
    ["Corner",110,35,"Mercedes-Tribüne Exit"],
    ["Straight",250,"Run to Mobil 1"],
    ["Corner",70,60,"Mobil 1 Kurve"],
    ["Straight",310,"Run to Motodrom"],
    ["Corner",45,90,"Sachs Approach"],
    ["Straight",140,"Stadium Entry"],
    ["Corner",140,25,"Sachs-Kurve"],
    ["Straight",178,"Run to Südkurve"],
    ["Corner",75,55,"Südkurve 1"],
    ["Straight",40,"Südkurve Mid"],
    ["Corner",85,60,"Südkurve 2"],
    ["Straight",267,"Finish"]]
AUT_MAP = [
    ["Straight",501,"Start"],
    ["Corner",85,38,"Niki Lauda Kurve"],
    ["Straight",1140,"Run to Remus"],
    ["Corner",135,15,"Remus Hairpin"],
    ["Straight",700,"Schlossgold Approach Downhill"],
    ["Corner",95,45,"Schlossgold"],
    ["Straight",300,"Run to Turn 5"],
    ["Corner",55,95,"Outer Kink"],
    ["Straight",171,"Run to Rauch"],
    ["Corner",85,60,"Rauch"],
    ["Straight",171,"Run to Wurth"],
    ["Corner",70,65,"Wurth Kurve"],
    ["Straight",171,"Run to Rindt Approach"],
    ["Corner",50,85,"Turn 8"],
    ["Straight",141,"Run to Rindt"],
    ["Corner",80,55,"Rindt Kurve"],
    ["Straight",127,"Run to Cashback"],
    ["Corner",80,48,"Cashback"],
    ["Straight",251,"Finish"]]
ITA_MAP = [
    ["Straight",1317,"Start"],
    ["Corner",90,15,"Variante del Rettifilo Entry"],
    ["Straight",25,"Rettifilo Mid"],
    ["Corner",85,18,"Variante del Rettifilo Exit"],
    ["Straight",1140,"Run to Roggia"],
    ["Corner",80,25,"Variante della Roggia Entry"],
    ["Straight",20,"Roggia Mid"],
    ["Corner",80,28,"Variante della Roggia Exit"],
    ["Straight",170,"Run to Lesmo 1"],
    ["Corner",65,60,"Lesmo 1"],
    ["Straight",170,"Run to Lesmo 2"],
    ["Corner",70,50,"Lesmo 2"],
    ["Straight",699,"Run to Ascari"],
    ["Corner",60,65,"Variante Ascari Entry"],
    ["Straight",25,"Ascari Mid 1"],
    ["Corner",45,80,"Variante Ascari Mid"],
    ["Straight",25,"Ascari Mid 2"],
    ["Corner",60,70,"Variante Ascari Exit"],
    ["Straight",1000,"Run to Parabolica"],
    ["Corner",180,110,"Parabolica"],
    ["Straight",400,"Finish"]]
HUN_MAP = [
    ["Straight",670,"Start"],
    ["Corner",160,18,"Turn 1"],
    ["Straight",390,"Run to Turn 2"],
    ["Corner",170,22,"Turn 2"],
    ["Straight",670,"Run to Turn 4"],
    ["Corner",70,75,"Mansell"],
    ["Straight",230,"Run to Turn 5"],
    ["Corner",110,40,"Turn 5"],
    ["Straight",143,"Run to Chicane"],
    ["Corner",85,20,"Chicane Entry"],
    ["Straight",25,"Chicane Mid"],
    ["Corner",85,25,"Chicane Exit"],
    ["Straight",110,"Run to Turn 8"],
    ["Corner",70,45,"Turn 8"],
    ["Straight",25,"Run to Turn 9"],
    ["Corner",75,45,"Turn 9"],
    ["Straight",140,"Run to Turn 10"],
    ["Corner",35,200,"Turn 10"],
    ["Straight",230,"Run to Turn 11"],
    ["Corner",85,60,"Turn 11"],
    ["Straight",140,"Run to Turn 12"],
    ["Corner",90,25,"Turn 12"],
    ["Straight",170,"Run to Turn 13"],
    ["Corner",170,18,"Turn 13"],
    ["Straight",270,"Run to Turn 14"],
    ["Corner",170,20,"Turn 14"],
    ["Straight",340,"Finish"]]
TUR_MAP = [
    ["Straight",500,"Start"],
    ["Corner",90,50,"Turn 1"],
    ["Straight",40,"Run to Turn 2"],
    ["Corner",90,90,"Turn 2"],
    ["Straight",400,"Run to Turn 3"],
    ["Corner",60,100,"Turn 3"],
    ["Straight",40,"Turn 3-4 Mid"],
    ["Corner",90,40,"Turn 4"],
    ["Straight",40,"Turn 4-5 Mid"],
    ["Corner",70,80,"Turn 5"],
    ["Straight",200,"Run to Turn 6"],
    ["Corner",90,60,"Turn 6"],
    ["Straight",400,"Run to Turn 7"],
    ["Corner",45,150,"Turn 7"],
    ["Straight",40,"Run to Turn 8"],
    ["Corner",200,160,"Turn 8"],
    ["Straight",140,"Run to Turn 9"],
    ["Corner",90,50,"Turn 9"],
    ["Straight",40,"Turn 9-10 Mid"],
    ["Corner",90,50,"Turn 10"],
    ["Straight",1400,"Back Straight"],
    ["Corner",90,30,"Turn 12"],
    ["Straight",40,"Turn 12-13 Mid"],
    ["Corner",90,35,"Turn 13"],
    ["Straight",40,"Turn 13-14 Mid"],
    ["Corner",90,45,"Turn 14"],
    ["Straight",431,"Finish"]]
AZE_MAP = [
    ["Straight",230,"Start"],
    ["Corner",90,25,"Turn 1"],
    ["Straight",340,"Run to Turn 2"],
    ["Corner",90,25,"Turn 2"],
    ["Straight",830,"Run to Turn 3"],
    ["Corner",90,25,"Turn 3"],
    ["Straight",140,"Run to Turn 4"],
    ["Corner",90,25,"Turn 4"],
    ["Straight",110,"Run to Turn 5"],
    ["Corner",80,40,"Chicane Entry"],
    ["Straight",15,"T5-T6 Mid"],
    ["Corner",85,35,"Chicane Exit"],
    ["Straight",140,"Run to Turn 7"],
    ["Corner",90,25,"Turn 7"],
    ["Straight",140,"Run to Castle Section"],
    ["Corner",90,12,"Castle Entry"],
    ["Straight",15,"Castle Mid 1"],
    ["Corner",45,15,"Turn 9"],
    ["Straight",15,"Castle Mid 2"],
    ["Corner",45,15,"Turn 10"],
    ["Straight",15,"Castle Mid 3"],
    ["Corner",80,15,"Turn 11"],
    ["Straight",100,"Run to Turn 12"],
    ["Corner",60,25,"Turn 12"],
    ["Straight",140,"Run to Turn 13"],
    ["Corner",90,20,"Turn 13"],
    ["Straight",70,"Run to Turn 14"],
    ["Corner",45,30,"Turn 14"],
    ["Straight",140,"Run to Turn 15"],
    ["Corner",80,35,"Downhill"],
    ["Straight",270,"Run to Turn 16"],
    ["Corner",90,25,"Turn 16"],
    ["Straight",2757,"Finish"]]
ABU_MAP = [
    ["Straight",541,"Start"],
    ["Corner",85,45,"Turn 1"],
    ["Straight",200,"Run to Turn 2"],
    ["Corner",45,120,"Turn 2"],
    ["Straight",25,"T2-T3 Mid"],
    ["Corner",60,100,"Turn 3"],
    ["Straight",40,"T3-T4 Mid"],
    ["Corner",90,80,"Turn 4"],
    ["Straight",170,"Run to Chicane"],
    ["Corner",90,25,"Chicane Entry"],
    ["Straight",25,"T5-T6 Mid"],
    ["Corner",90,25,"Chicane Exit"],
    ["Straight",40,"Run to Hairpin"],
    ["Corner",180,12,"Hairpin"],
    ["Straight",1710,"Back Straight 1"],
    ["Corner",90,20,"Chicane Entry"],
    ["Straight",25,"T8-T9 Mid"],
    ["Corner",90,20,"Chicane Exit"],
    ["Straight",25,"T9-T10 Mid"],
    ["Corner",30,200,"Sweeper"],
    ["Straight",700,"Back Straight 2"],
    ["Corner",90,25,"Marina Complex Entry"],
    ["Straight",25,"T11-T12 Mid"],
    ["Corner",90,25,"Marina Complex Mid"],
    ["Straight",25,"T12-T13 Mid"],
    ["Corner",60,60,"Marina Complex Exit"],
    ["Straight",70,"Run to Turn 14"],
    ["Corner",90,35,"Turn 14"],
    ["Straight",140,"Run to Turn 15"],
    ["Corner",90,40,"Turn 15"],
    ["Straight",20,"T15-T16 Mid"],
    ["Corner",90,40,"Turn 16"],
    ["Straight",70,"Run to Hotel"],
    ["Corner",90,30,"Hotel Entry"],
    ["Straight",25,"Hotel Mid 1"],
    ["Corner",90,30,"Underpass"],
    ["Straight",25,"Hotel Mid 2"],
    ["Corner",90,30,"Hotel Exit"],
    ["Straight",140,"Run to Turn 20"],
    ["Corner",90,45,"Turn 20"],
    ["Straight",70,"Run to Turn 21"],
    ["Corner",90,40,"Turn 21"],
    ["Straight",171,"Finish"]]
BHR_MAP = [
    ["Straight",830,"Start"],
    ["Corner",120,20,"Michael Schumacher"],
    ["Straight",25,"T1-T2 Mid"],
    ["Corner",65,45,"Turn 2"],
    ["Straight",990,"Run to Turn 4"],
    ["Corner",100,30,"Turn 4"],
    ["Straight",230,"Run to Turn 5"],
    ["Corner",60,110,"Turn 5"],
    ["Straight",25,"T5-T6 Mid"],
    ["Corner",50,100,"Turn 6"],
    ["Straight",25,"T6-T7 Mid"],
    ["Corner",60,90,"Turn 7"],
    ["Straight",170,"Run to Turn 8"],
    ["Corner",150,18,"Hairpin"],
    ["Straight",230,"Run to Turn 9"],
    ["Corner",60,50,"Turn 9"],
    ["Straight",25,"T9-T10 Mid"],
    ["Corner",110,25,"Off-camber"],
    ["Straight",570,"Back Straight 1"],
    ["Corner",80,55,"Turn 11"],
    ["Straight",369,"Back Straight 2"],
    ["Corner",85,45,"Turn 13"],
    ["Straight",570,"Run to Turn 14"],
    ["Corner",85,40,"Turn 14"],
    ["Straight",40,"T14-T15 Mid"],
    ["Corner",45,65,"Turn 15"],
    ["Straight",470,"Finish"]]
AUS_MAP = [
    ["Straight",609,"Start"],
    ["Corner",85,45,"Jones"],
    ["Straight",25,"T1-T2 Mid"],
    ["Corner",75,55,"Brabham"],
    ["Straight",500,"Run to Turn 3"],
    ["Corner",95,25,"Sports Centre"],
    ["Straight",25,"T3-T4 Mid"],
    ["Corner",85,30,"Turn 4"],
    ["Straight",300,"Run to Whiteford"],
    ["Corner",35,180,"Whiteford"],
    ["Straight",300,"Run to Turn 6"],
    ["Corner",85,35,"Turn 6"],
    ["Straight",170,"Run to Turn 7"],
    ["Corner",40,150,"Turn 7"],
    ["Straight",170,"Run to Turn 8"],
    ["Corner",45,130,"Turn 8"],
    ["Straight",300,"Run to Clark Chicane"],
    ["Corner",90,25,"Clark Chicane Entry"],
    ["Straight",25,"T9-T10 Mid"],
    ["Corner",85,30,"Clark Chicane Exit"],
    ["Straight",670,"Lakeside Drive"],
    ["Corner",65,80,"Fast Chicane Entry"],
    ["Straight",25,"T11-T12 Mid"],
    ["Corner",55,95,"Waite"],
    ["Straight",300,"Run to Ascari"],
    ["Corner",90,35,"Ascari"],
    ["Straight",170,"Run to Stewart"],
    ["Corner",65,75,"Stewart"],
    ["Straight",300,"Run to Prost"],
    ["Corner",110,22,"Prost"],
    ["Straight",40,"T15-T16 Mid"],
    ["Corner",85,40,"Turn 16"],
    ["Straight",274,"Finish"]]
SIN_MAP = [
    ["Straight",274,"Start"],
    ["Corner",90,25,"Turn 1"],
    ["Straight",20,"T1-T2 Mid"],
    ["Corner",45,20,"Turn 2"],
    ["Straight",20,"T2-T3 Mid"],
    ["Corner",60,25,"Turn 3"],
    ["Straight",170,"Run to Turn 4"],
    ["Corner",90,20,"Turn 4"],
    ["Straight",270,"Run to Turn 5"],
    ["Corner",90,25,"Turn 5"],
    ["Straight",70,"Run to Turn 6"],
    ["Corner",90,20,"Turn 6"],
    ["Straight",1000,"Raffles Boulevard"],
    ["Corner",90,25,"Turn 7"],
    ["Straight",20,"T7-T8 Mid"],
    ["Corner",90,20,"Turn 8"],
    ["Straight",170,"Run to Turn 9"],
    ["Corner",90,20,"Turn 9"],
    ["Straight",340,"St. Andrew's Road"],
    ["Corner",80,15,"Singapore Sling Entry"],
    ["Straight",20,"Sling Mid 1"],
    ["Corner",85,15,"Singapore Sling Mid"],
    ["Straight",20,"Sling Mid 2"],
    ["Corner",80,15,"Singapore Sling Exit"],
    ["Straight",140,"Run to Turn 11"],
    ["Corner",90,25,"Turn 11"],
    ["Straight",110,"Anderson Bridge"],
    ["Corner",45,30,"Turn 12"],
    ["Straight",70,"Run to Turn 13"],
    ["Corner",180,12,"Hairpin"],
    ["Straight",670,"Esplanade Drive"],
    ["Corner",90,25,"Turn 14"],
    ["Straight",70,"Run to Turn 15"],
    ["Corner",90,20,"Turn 15"],
    ["Straight",70,"Run to Turn 16"],
    ["Corner",90,25,"Turn 16"],
    ["Straight",40,"Run to Turn 17"],
    ["Corner",90,20,"Turn 17"],
    ["Straight",140,"Run to Turn 18"],
    ["Corner",90,20,"Grandstand Entry"],
    ["Straight",20,"T18-T19 Mid"],
    ["Corner",90,20,"Grandstand Exit"],
    ["Straight",40,"Run to Turn 20"],
    ["Corner",90,25,"Turn 20"],
    ["Straight",70,"Run to Turn 21"],
    ["Corner",90,25,"Turn 21"],
    ["Straight",200,"Run to Turn 22"],
    ["Corner",90,25,"Turn 22"],
    ["Straight",70,"Run to Turn 23"],
    ["Corner",90,25,"Turn 23"],
    ["Straight",159,"Finish"]]
MAL_MAP = [
    ["Straight",640,"Pit Straight Start"],
    ["Corner",110,30,"Turn 1"],
    ["Straight",25,"T1-T2 Mid"],
    ["Corner",110,25,"Turn 2"],
    ["Straight",767,"Run to Turn 4"],
    ["Corner",90,45,"Turn 4"],
    ["Straight",230,"Run to Turn 5"],
    ["Corner",65,85,"Turn 5"],
    ["Straight",25,"T5-T6 Mid"],
    ["Corner",65,80,"Turn 6"],
    ["Straight",230,"Run to Turn 7"],
    ["Corner",85,50,"Turn 7"],
    ["Straight",25,"T7-T8 Mid"],
    ["Corner",80,55,"Turn 8"],
    ["Straight",230,"Run to Turn 9"],
    ["Corner",120,20,"Turn 9"],
    ["Straight",140,"Run to Turn 10"],
    ["Corner",45,120,"Turn 10"],
    ["Straight",269,"Run to Turn 11"],
    ["Corner",80,60,"Turn 11"],
    ["Straight",140,"Run to Turn 12"],
    ["Corner",40,110,"Turn 12"],
    ["Straight",25,"T12-T13 Mid"],
    ["Corner",50,110,"Turn 13"],
    ["Straight",340,"Run to Turn 14"],
    ["Corner",100,35,"Turn 14"],
    ["Straight",1083,"Back Straight"],
    ["Corner",180,20,"Hairpin"],
    ["Straight",343,"Pit Straight Finish"]]
CHN_MAP = [
    ["Straight",570,"Start"],
    ["Corner",120,50,"Snail Entry"],
    ["Straight",25,"T1-T2 Mid"],
    ["Corner",100,25,"Turn 2"],
    ["Straight",25,"T2-T3 Mid"],
    ["Corner",80,20,"Turn 3"],
    ["Straight",25,"T3-T4 Mid"],
    ["Corner",90,40,"Snail Exit"],
    ["Straight",230,"Run to Turn 5"],
    ["Corner",60,100,"Turn 5"],
    ["Straight",340,"Run to Turn 6"],
    ["Corner",140,20,"Hairpin"],
    ["Straight",340,"Run to Turn 7"],
    ["Corner",65,140,"Turn 7"],
    ["Straight",25,"T7-T8 Mid"],
    ["Corner",70,120,"Turn 8"],
    ["Straight",140,"Run to Turn 9"],
    ["Corner",90,30,"Turn 9"],
    ["Straight",40,"T9-T10 Mid"],
    ["Corner",60,45,"Turn 10"],
    ["Straight",140,"Run to Turn 11"],
    ["Corner",90,35,"Turn 11"],
    ["Straight",40,"T11-T12 Mid"],
    ["Corner",90,40,"Turn 12"],
    ["Straight",25,"T12-T13 Mid"],
    ["Corner",110,60,"Banked Sweeper"],
    ["Straight",1645,"Back Straight"],
    ["Corner",160,18,"Hairpin"],
    ["Straight",170,"Run to Turn 15"],
    ["Corner",50,60,"Turn 15"],
    ["Straight",140,"Run to Turn 16"],
    ["Corner",90,40,"Turn 16"],
    ["Straight",340,"Finish"]]
JPN_MAP = [
    ["Straight",664,"Start"],
    ["Corner",45,120,"Turn 1"],
    ["Straight",25,"T1-T2 Mid"],
    ["Corner",90,60,"Turn 2"],
    ["Straight",70,"Run to Esses"],
    ["Corner",60,85,"Esses 1"],
    ["Straight",25,"Esses 1-2 Mid"],
    ["Corner",65,80,"Esses 2"],
    ["Straight",25,"Esses 2-3 Mid"],
    ["Corner",60,80,"Esses 3"],
    ["Straight",25,"Esses 3-4 Mid"],
    ["Corner",65,75,"Esses 4"],
    ["Straight",40,"Run to Dunlop"],
    ["Corner",90,110,"Dunlop Curve"],
    ["Straight",270,"Run to Degner"],
    ["Corner",70,70,"Degner 1"],
    ["Straight",25,"Degner Mid"],
    ["Corner",80,45,"Degner 2"],
    ["Straight",400,"Underpass"],
    ["Corner",150,18,"Hairpin"],
    ["Straight",470,"Run to Spoon"],
    ["Corner",80,75,"Spoon Curve Entry"],
    ["Straight",70,"Spoon Mid"],
    ["Corner",90,60,"Spoon Curve Exit"],
    ["Straight",1100,"Crossover"],
    ["Corner",45,250,"130R"],
    ["Straight",270,"Run to Casio Triangle"],
    ["Corner",90,25,"Casio Triangle Entry"],
    ["Straight",25,"Chicane Mid"],
    ["Corner",90,25,"Casio Triangle Exit"],
    ["Straight",430,"Run to Final Corner"],
    ["Corner",45,150,"Final Corner"],
    ["Straight",376,"Finish"]]
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
POR_MAP = [
    ["Straight",890,"Start"],
    ["Corner",75,75,"Primeira"],
    ["Straight",45,"T1-T2 Mid"],
    ["Corner",55,115,"Turn 2"],
    ["Straight",245,"Run to Turn 3"],
    ["Corner",120,24,"Turn 3"],
    ["Straight",210,"Run to Turn 4"],
    ["Corner",90,55,"Turn 4"],
    ["Straight",470,"Run to Torre VIP"],
    ["Corner",165,18,"Torre VIP Hairpin"],
    ["Straight",310,"Run to Turn 7"],
    ["Corner",45,160,"Turn 7"],
    ["Straight",170,"Run to Turn 8"],
    ["Corner",110,36,"Turn 8"],
    ["Straight",250,"Run to Craig Jones"],
    ["Corner",65,110,"Craig Jones"],
    ["Straight",140,"Run to Portimão"],
    ["Corner",140,42,"Portimão Bend"],
    ["Straight",237,"Run to Turn 13"],
    ["Corner",115,28,"Turn 13"],
    ["Straight",140,"Run to Turn 14"],
    ["Corner",95,45,"Turn 14"],
    ["Straight",200,"Run to Galp"],
    ["Corner",85,135,"Galp Curve"],
    ["Straight",197,"Finish"]]
JER_MAP = [
    ["Straight",540,"Start"],
    ["Corner",105,35,"Expo 92"],
    ["Straight",250,"Run to Michelin"],
    ["Corner",145,22,"Michelin"],
    ["Straight",143,"Run to Turn 3"],
    ["Corner",60,95,"Turn 3"],
    ["Straight",176,"Run to Sito Pons"],
    ["Corner",100,85,"Sito Pons"],
    ["Straight",570,"Back Straight"],
    ["Corner",160,18,"Dry Sac"],
    ["Straight",231,"Run to Turn 7"],
    ["Corner",65,115,"Turn 7"],
    ["Straight",217,"Run to Aspar"],
    ["Corner",115,48,"Aspar"],
    ["Straight",167,"Run to Nieto"],
    ["Corner",95,45,"Ángel Nieto"],
    ["Straight",70,"Nieto-Peluqui Mid"],
    ["Corner",90,48,"Peluqui"],
    ["Straight",243,"Run to Álex Crivillé"],
    ["Corner",65,140,"Álex Crivillé"],
    ["Straight",230,"Run to Ferrari"],
    ["Corner",75,130,"Curva Ferrari"],
    ["Straight",237,"Run to Jorge Lorenzo"],
    ["Corner",155,17,"Jorge Lorenzo Hairpin"],
    ["Straight",183,"Finish"]]
IMO_MAP = [
    ["Straight",760,"Start"],
    ["Corner",65,65,"Tamburello Entry"],
    ["Straight",30,"Tamburello Mid 1"],
    ["Corner",65,65,"Tamburello Apex"],
    ["Straight",30,"Tamburello Mid 2"],
    ["Corner",55,75,"Tamburello Exit"],
    ["Straight",420,"Run to Villeneuve"],
    ["Corner",65,55,"Villeneuve Entry"],
    ["Straight",30,"Villeneuve Mid"],
    ["Corner",75,50,"Villeneuve Exit"],
    ["Straight",230,"Run to Tosa"],
    ["Corner",165,20,"Tosa Hairpin"],
    ["Straight",500,"Run to Piratella"],
    ["Corner",85,80,"Piratella"],
    ["Straight",400,"Run to Acque Minerali"],
    ["Corner",60,70,"Acque Minerali Entry"],
    ["Straight",30,"Acque Minerali Mid"],
    ["Corner",105,38,"Acque Minerali Exit"],
    ["Straight",430,"Run to Variante Alta"],
    ["Corner",80,22,"Variante Alta Entry"],
    ["Straight",30,"Variante Alta Mid"],
    ["Corner",80,22,"Variante Alta Exit"],
    ["Straight",570,"Run to Rivazza"],
    ["Corner",90,42,"Rivazza 1"],
    ["Straight",78,"Rivazza Mid"],
    ["Corner",95,40,"Rivazza 2"],
    ["Straight",511,"Finish"]]
MUG_MAP = [
    ["Straight",1067,"Main Straight"],
    ["Corner",135,38,"San Donato"],
    ["Straight",170,"Run to Luco"],
    ["Corner",70,70,"Luco"],
    ["Straight",40,"Luco-Poggio Mid"],
    ["Corner",85,65,"Poggio Secco"],
    ["Straight",267,"Run to Materassi"],
    ["Corner",65,95,"Materassi"],
    ["Straight",34,"Materassi-Borgo Mid"],
    ["Corner",80,85,"Borgo San Lorenzo"],
    ["Straight",254,"Run to Casanova"],
    ["Corner",60,120,"Casanova"],
    ["Straight",34,"Casanova-Savelli Mid"],
    ["Corner",70,115,"Savelli"],
    ["Straight",217,"Run to Arrabbiata"],
    ["Corner",85,125,"Arrabbiata 1"],
    ["Straight",134,"Arrabbiata Link"],
    ["Corner",80,130,"Arrabbiata 2"],
    ["Straight",276,"Run to Scarperia"],
    ["Corner",90,38,"Scarperia"],
    ["Straight",31,"Scarperia-Palagio Mid"],
    ["Corner",80,45,"Palagio"],
    ["Straight",314,"Run to Correntaio"],
    ["Corner",145,42,"Correntaio"],
    ["Straight",214,"Run to Biondetti"],
    ["Corner",55,110,"Biondetti 1"],
    ["Straight",31,"Biondetti Mid"],
    ["Corner",55,110,"Biondetti 2"],
    ["Straight",244,"Run to Bucine"],
    ["Corner",145,48,"Bucine"],
    ["Straight",223,"Finish"]]
BRH_MAP = [
    ["Straight",425,"Brabham Straight"],
    ["Corner",85,60,"Paddock Hill Bend"],
    ["Straight",230,"Hailwood Hill"],
    ["Corner",175,18,"Druids Hairpin"],
    ["Straight",230,"Run to Graham Hill"],
    ["Corner",80,52,"Graham Hill Bend"],
    ["Straight",400,"Cooper Straight"],
    ["Corner",90,68,"South Bank"],
    ["Straight",540,"Pilgrims Drop"],
    ["Corner",70,120,"Hawthorns Bend"],
    ["Straight",310,"Hawthorns Hill"],
    ["Corner",85,70,"Westfield Bend"],
    ["Straight",270,"Dingle Dell Approach"],
    ["Corner",65,85,"Dingle Dell Corner"],
    ["Straight",310,"Run to Stirlings"],
    ["Corner",105,42,"Stirlings Bend"],
    ["Straight",340,"Run to Clearways"],
    ["Corner",110,70,"Clearways"],
    ["Straight",30,"Clearways-Clark Mid"],
    ["Corner",35,165,"Clark Curve"],
    ["Straight",140,"Finish"]]
NOR_MAP = [
    ["Straight",819,"Start-und-Ziel-Gerade"],
    ["Corner",180,32,"Südkehre"],
    ["Straight",1110,"Gegengerade"],
    ["Corner",170,36,"Nordkehre"],
    ["Straight",490,"Run to Hatzenbach"],
    ["Corner",75,55,"Hatzenbach 1"],
    ["Straight",110,"Hatzenbach Mid"],
    ["Corner",85,48,"Hatzenbach 2"],
    ["Straight",430,"Run to Hocheichen"],
    ["Corner",70,85,"Hocheichen"],
    ["Straight",540,"Quiddelbacher Höhe"],
    ["Corner",65,110,"Flugplatz"],
    ["Straight",1170,"Run to Schwedenkreuz"],
    ["Corner",55,180,"Schwedenkreuz"],
    ["Straight",570,"Run to Aremberg"],
    ["Corner",105,48,"Aremberg"],
    ["Straight",1040,"Fuchsröhre"],
    ["Corner",90,52,"Adenauer Forst Entry"],
    ["Straight",45,"Adenauer Forst Mid"],
    ["Corner",95,42,"Adenauer Forst Exit"],
    ["Straight",570,"Run to Metzgesfeld"],
    ["Corner",80,95,"Metzgesfeld"],
    ["Straight",410,"Run to Kallenhard"],
    ["Corner",115,45,"Kallenhard"],
    ["Straight",460,"Spiegelkurve Approach"],
    ["Corner",95,55,"Wehrseifen"],
    ["Straight",440,"Run to Ex-Mühle"],
    ["Corner",120,38,"Ex-Mühle"],
    ["Straight",570,"Lauda-Links"],
    ["Corner",105,52,"Bergwerk"],
    ["Straight",1570,"Kesselchen"],
    ["Corner",75,90,"Klostertal 1"],
    ["Straight",410,"Klostertal Climb"],
    ["Corner",125,35,"Klostertal 2"],
    ["Straight",540,"Steilstrecke"],
    ["Corner",195,28,"Caracciola-Karussell"],
    ["Straight",719,"Run to Hohe Acht"],
    ["Corner",95,45,"Hohe Acht"],
    ["Straight",467,"Hedwigshöhe"],
    ["Corner",85,55,"Wippermann"],
    ["Straight",474,"Eschbach"],
    ["Corner",105,50,"Brünnchen 1"],
    ["Straight",190,"Brünnchen Mid"],
    ["Corner",80,68,"Brünnchen 2"],
    ["Straight",540,"Eiskurve Approach"],
    ["Corner",75,85,"Pflanzgarten 1"],
    ["Straight",447,"Sprunghügel"],
    ["Corner",70,115,"Pflanzgarten 2"],
    ["Straight",583,"Stefan-Bellof-S"],
    ["Corner",110,48,"Schwalbenschwanz"],
    ["Straight",383,"Run to Kleines Karussell"],
    ["Corner",145,32,"Kleines Karussell"],
    ["Straight",477,"Run to Galgenkopf"],
    ["Corner",95,70,"Galgenkopf"],
    ["Straight",3010,"Döttinger Höhe"],
    ["Corner",55,155,"Antoniusbuche"],
    ["Straight",570,"Tiergarten"],
    ["Corner",75,38,"Hohenrain-Schikane Entry"],
    ["Straight",25,"Hohenrain Mid"],
    ["Corner",75,40,"Hohenrain-Schikane Exit"],
    ["Straight",751,"Finish"]]
LMS_MAP = [
    ["Straight",670,"Start"],
    ["Corner",50,185,"Dunlop Curve"],
    ["Straight",270,"Dunlop Bridge"],
    ["Corner",80,42,"Dunlop Chicane Entry"],
    ["Straight",30,"Dunlop Chicane Mid"],
    ["Corner",75,45,"Dunlop Chicane Exit"],
    ["Straight",471,"Run to Forest Esses"],
    ["Corner",65,110,"Esses Entry"],
    ["Straight",134,"Esses Mid"],
    ["Corner",70,105,"Esses Exit"],
    ["Straight",383,"Run to Tertre Rouge"],
    ["Corner",95,62,"Tertre Rouge"],
    ["Straight",1677,"Mulsanne Straight I"],
    ["Corner",85,26,"Forza Chicane Entry"],
    ["Straight",30,"Forza Chicane Mid"],
    ["Corner",85,28,"Forza Chicane Exit"],
    ["Straight",1740,"Mulsanne Straight II"],
    ["Corner",85,26,"Michelin Chicane Entry"],
    ["Straight",30,"Michelin Chicane Mid"],
    ["Corner",85,28,"Michelin Chicane Exit"],
    ["Straight",1600,"Mulsanne Straight III"],
    ["Corner",40,220,"Mulsanne Kink"],
    ["Straight",341,"Run to Mulsanne Corner"],
    ["Corner",145,20,"Mulsanne Corner"],
    ["Straight",1340,"Run to Indianapolis"],
    ["Corner",45,190,"Indianapolis Entry"],
    ["Straight",143,"Indianapolis Mid"],
    ["Corner",95,48,"Indianapolis"],
    ["Straight",430,"Run to Arnage"],
    ["Corner",110,22,"Arnage"],
    ["Straight",1400,"Run to Porsche Curves"],
    ["Corner",65,155,"Porsche Curve 1"],
    ["Straight",91,"Porsche Link 1"],
    ["Corner",75,140,"Porsche Curve 2"],
    ["Straight",91,"Porsche Link 2"],
    ["Corner",80,125,"Karting"],
    ["Straight",104,"Corvette Approach"],
    ["Corner",85,95,"Corvette Curves"],
    ["Straight",340,"Run to Ford Chicanes"],
    ["Corner",85,24,"Ford Chicane 1"],
    ["Straight",50,"Ford Mid"],
    ["Corner",85,22,"Ford Chicane 2"],
    ["Straight",249,"Finish"]]
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
IRL_MAP = [
    ["Straight",940,"Moycullen Main Straight"],
    ["Corner",75,85,"Moycullen Cross"],
    ["Straight",1310,"Ballyquirke Straight"],
    ["Corner",55,165,"Ballyquirke Sweep"],
    ["Straight",1140,"Run to Clydagh"],
    ["Corner",80,95,"Clydagh Bend"],
    ["Straight",1540,"Doon Straight"],
    ["Corner",95,58,"Doon West"],
    ["Straight",830,"Run to Rosscahill"],
    ["Corner",85,62,"Rosscahill Village"],
    ["Straight",270,"Rosscahill Link"],
    ["Corner",70,90,"Rosscahill Woods"],
    ["Straight",2810,"Killarone Straight"],
    ["Corner",115,24,"Killarone Junction"],
    ["Straight",780,"Killarone Lane"],
    ["Corner",95,42,"Connemara Entry"],
    ["Straight",540,"Stone Wall Run"],
    ["Corner",85,38,"Peat Bog Bend"],
    ["Straight",270,"Bogland Mid"],
    ["Corner",90,35,"Carraroe Kink"],
    ["Straight",780,"Run to Laghtgannon"],
    ["Corner",130,26,"Laghtgannon Hairpin"],
    ["Straight",945,"Laghtgannon Ridge"],
    ["Corner",75,70,"Oughterard Crest"],
    ["Straight",710,"Run to Gortmore"],
    ["Corner",105,36,"Gortmore Esses Entry"],
    ["Straight",50,"Gortmore Mid"],
    ["Corner",100,38,"Gortmore Esses Exit"],
    ["Straight",770,"Gortmore Valley"],
    ["Corner",85,52,"Carrowmore Bend"],
    ["Straight",870,"Corrib Approach"],
    ["Corner",90,48,"Lough Corrib Bend"],
    ["Straight",910,"Run to Knockferry Cross"],
    ["Corner",125,22,"Knockferry Junction"],
    ["Straight",1270,"Knockferry Road"],
    ["Corner",65,130,"North Shore Sweep"],
    ["Straight",1070,"Ross Lake Straight"],
    ["Corner",85,75,"Ross Lake Bend"],
    ["Straight",740,"Ross Demesne"],
    ["Corner",70,105,"Lakeside Curve"],
    ["Straight",1210,"Run to Killannin"],
    ["Corner",95,46,"Killannin Church"],
    ["Straight",570,"Killannin Run"],
    ["Corner",80,68,"Tullokyne"],
    ["Straight",910,"Run to Uggool"],
    ["Corner",75,95,"Uggool Sweep"],
    ["Straight",1370,"Moycullen Approach"],
    ["Corner",90,44,"Galway Chicane Entry"],
    ["Straight",25,"Galway Chicane Mid"],
    ["Corner",90,48,"Galway Chicane Exit"],
    ["Straight",670,"Finish"]]
SCO_MAP = [
    ["Straight",869,"Princes Street Start"],
    ["Corner",35,190,"Scott Monument Kink"],
    ["Straight",430,"Waterloo Place"],
    ["Corner",65,95,"Calton Hill Entry"],
    ["Straight",540,"Regent Road"],
    ["Corner",75,70,"Burns Monument"],
    ["Straight",430,"Run to Abbeyhill"],
    ["Corner",175,16,"Abbeyhill Hairpin"],
    ["Straight",540,"London Road"],
    ["Corner",90,26,"Elm Row Junction"],
    ["Straight",1170,"A900 Leith Walk"],
    ["Corner",50,140,"Pilrig Sweep"],
    ["Straight",700,"Foot of the Walk"],
    ["Corner",95,22,"Duke Street"],
    ["Straight",600,"Great Junction Street"],
    ["Corner",80,42,"Coalie Park Corner"],
    ["Straight",1370,"Ferry Road East"],
    ["Corner",45,170,"Inverleith Kink"],
    ["Straight",1470,"Ferry Road West"],
    ["Corner",60,120,"Drylaw Sweep"],
    ["Straight",570,"Run to Crewe Toll"],
    ["Corner",115,24,"Crewe Toll Roundabout"],
    ["Straight",780,"Crewe Road South"],
    ["Corner",75,85,"Orchard Brae"],
    ["Straight",540,"Dean Cemetery Run"],
    ["Corner",85,55,"Old Dean Bend"],
    ["Straight",600,"Ravelston Terrace"],
    ["Corner",90,34,"St. Andrew's Corner"],
    ["Straight",310,"Belford Road"],
    ["Corner",85,28,"Douglas Gardens"],
    ["Straight",170,"Run to Chester Street"],
    ["Corner",95,18,"Chester Street Chicane"],
    ["Straight",170,"Drumsheugh Gardens"],
    ["Corner",90,22,"Queensferry Street"],
    ["Straight",290,"West End Approach"],
    ["Corner",90,32,"Princes Street Entry"],
    ["Straight",219,"Finish"]]
ANT_MAP = [
    ["Straight",400,"Hadrian's Gate Start"],
    ["Corner",88,22,"İsmetpaşa Junction"],
    ["Straight",430,"Cengiz Toytunç Straight"],
    ["Corner",90,20,"Start Hotel Corner"],
    ["Straight",540,"Cebesoy Upper Straight"],
    ["Corner",35,180,"Cebesoy Kink"],
    ["Straight",610,"Cebesoy Lower Straight"],
    ["Corner",85,30,"Burhanettin Onat Entry"],
    ["Straight",250,"Burhanettin Onat Link"],
    ["Corner",75,45,"Sampi Sweep"],
    ["Straight",370,"Run to Tevfik Işık"],
    ["Corner",95,22,"Tevfik Işık Junction"],
    ["Straight",310,"Tevfik Işık Boulevard"],
    ["Corner",80,32,"Karaalioğlu Entry"],
    ["Straight",30,"Falez Chicane Mid"],
    ["Corner",80,30,"Karaalioğlu Exit"],
    ["Straight",230,"Park Approach"],
    ["Corner",95,22,"Işıklar Entry"],
    ["Straight",760,"Işıklar Straight"],
    ["Corner",45,125,"Tramway Sweep"],
    ["Straight",270,"Atatürk Avenue"],
    ["Corner",65,45,"Kaleiçi Curve"],
    ["Straight",423,"Finish"]]
ABQ_MAP = [
    ["Straight",1570,"NM-47 Isleta Start"],
    ["Corner",45,190,"Isleta Lakes Sweep"],
    ["Straight",2470,"Rio Grande East Straight"],
    ["Corner",55,150,"Cottonwood Curve"],
    ["Straight",2140,"Bosque Approach"],
    ["Corner",75,95,"Bosque Farms Entry"],
    ["Straight",1870,"Bosque Farms Boulevard"],
    ["Corner",65,110,"Bosque Loop Bend"],
    ["Straight",2190,"Bosque South Straight"],
    ["Corner",80,75,"Peralta North Bend"],
    ["Straight",1710,"Peralta Main Straight"],
    ["Corner",60,130,"Peralta Sweep"],
    ["Straight",1990,"Valencia Straight"],
    ["Corner",85,55,"Valencia Cross"],
    ["Straight",1740,"Run to NM-6 Junction"],
    ["Corner",100,26,"NM-6 Junction"],
    ["Straight",1110,"NM-6 Bridge Approach"],
    ["Corner",45,165,"Bosque River Kink"],
    ["Straight",990,"Rio Grande Bridge"],
    ["Corner",70,85,"West Bank Bend"],
    ["Straight",1470,"Main Street East"],
    ["Corner",65,90,"Luna Avenue Sweep"],
    ["Straight",1740,"Los Lunas Straight"],
    ["Corner",95,22,"Los Lunas 314 Junction"],
    ["Straight",1380,"NM-314 North Start"],
    ["Corner",50,160,"Rail Runner Sweep"],
    ["Straight",2140,"Rio Abajo Straight"],
    ["Corner",75,80,"Los Lentis Bend"],
    ["Straight",1610,"Santa Fe Rail Straight"],
    ["Corner",65,105,"Mesa View Curve"],
    ["Straight",1940,"Alameda Valley Straight"],
    ["Corner",85,62,"Isleta South Entry"],
    ["Straight",1490,"Pueblo Approach"],
    ["Corner",70,95,"San Agustin Bend"],
    ["Straight",2510,"NM-314 North Blast"],
    ["Corner",105,24,"NM-317 Junction"],
    ["Straight",1190,"NM-317 Isleta Spur"],
    ["Corner",85,42,"Isleta Pueblo Bend"],
    ["Straight",760,"Tribal Road Run"],
    ["Corner",90,34,"CanAm On-Ramp"],
    ["Straight",2670,"CanAm Highway (I-25)"],
    ["Corner",40,240,"Rio Grande Valley Kink"],
    ["Straight",2940,"I-25 High-Speed Straight"],
    ["Corner",55,175,"Exit 215 Sweep"],
    ["Straight",919,"Broadway Interchange"],
    ["Corner",95,32,"NM-47 Return Ramp"],
    ["Straight",1159,"Finish"]]
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
class Track:
    def __init__(self,title,GP,city,country,air_density,rain_prob,volatility,abrasiveness,heat_index,theoretical_length,map,status,layout):
        self.title = title
        self.GP = GP
        self.city = city
        self.country = country
        self.air_density = air_density
        self.rain_prob = rain_prob
        self.volatility = volatility
        self.abrasiveness = abrasiveness
        self.heat_index = heat_index
        self.theoretical_length = theoretical_length
        self.map = map
        self.status = status
        self.layout = layout
        self.target_lap = math.ceil(REG.SPORT.SESSION_DISTANCE/self.theoretical_length)
    @property
    def turns(self):
        return sum(1 for segment in self.map if segment[0] == "Corner")
    @property
    def calculated_length(self):
        total = 0.0
        for segment in self.map:
            if segment[0] == "Straight":
                total += segment[1]
            elif segment[0] == "Corner":
                total += 2*math.pi*segment[2]*(segment[1]/360.0)
        return round(total/PHY.FIXED_METER_TO_KILOMETER_CONVERSION_MULTIPLIER,3)
    @property
    def aero_index(self):
        str_m = sum(s[1] for s in self.map if s[0] == "Straight")
        fast_str_m = sum(s[1] for s in self.map if s[0] == "Straight" and s[1] >= CAL.AERO.TRACK_FAST_STR_M)
        cor_m = sum(2*math.pi*s[2]*(s[1]/360.0) for s in self.map if s[0] == "Corner")
        tot_m = max(1.0,str_m+cor_m)
        deg_per_km = sum(s[1] for s in self.map if s[0] == "Corner")/(tot_m/PHY.FIXED_METER_TO_KILOMETER_CONVERSION_MULTIPLIER)
        fast_frac = fast_str_m/tot_m
        score = ((deg_per_km-CAL.AERO.TRACK_DEG_REF)/CAL.AERO.TRACK_DEG_SPAN)-((fast_frac-CAL.AERO.TRACK_FAST_FRAC_REF)*CAL.AERO.TRACK_FAST_FRAC_WEIGHT)
        return round(max(-1.0,min(1.0,score)),3)
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
MON = Track("Monaco Grand Prix","Circuit de Monaco","Monte Carlo","Monaco",1.176,0.17,0.25,-0.67,-0.11,3.337,MON_MAP,"Official Circuit","2015-Present")
ESP = Track("Spanish Grand Prix","Circuit de Barcelona-Catalunya","Montmeló","Spain",1.203,0.11,0.19,1.11,-0.07,4.657,ESP_MAP,"Official Circuit","2007-2020")
USA = Track("United States Grand Prix","Circuit of the Americas","Austin","USA",1.154,0.23,0.27,0.47,0.14,5.514,USA_MAP,"Official Circuit","2012-Present")
CAN = Track("Canadian Grand Prix","Circuit Gilles Villeneuve","Montreal","Canada",1.217,0.23,0.27,-0.57,-0.37,4.361,CAN_MAP,"Official Circuit","2002-Present")
MEX = Track("Mexican Grand Prix","Autódromo Hermanos Rodríguez","Mexico City","Mexico",0.943,0.07,0.14,-0.64,0.11,4.304,MEX_MAP,"Official Circuit","2015-Present")
BRA = Track("Brazilian Grand Prix","Autódromo José Carlos Pace","São Paulo","Brazil",1.137,0.11,0.19,0.23,-0.14,4.309,BRA_MAP,"Official Circuit","2000-Present")
GBR = Track("British Grand Prix","Silverstone Circuit","Silverstone","United Kingdom",1.197,0.21,0.19,0.76,-0.17,5.891,GBR_MAP,"Official Circuit","2011-Present")
NET = Track("Dutch Grand Prix","Circuit Zandvoort","Zandvoort","Netherlands",1.217,0.21,0.29,0.67,-0.19,4.259,NET_MAP,"Official Circuit","2020-Present")
BEL = Track("Belgian Grand Prix","Circuit de Spa-Francorchamps","Stavelot","Belgium",1.117,0.17,0.27,0.00,-0.27,7.004,BEL_MAP,"Official Circuit","2007-Present")
FRA = Track("French Grand Prix","Circuit Paul Ricard","Le Castellet","France",1.143,0.07,0.07,0.43,0.17,5.843,FRA_MAP,"Official Circuit","2018-Present")
GER = Track("German Grand Prix","Hockenheimring","Hockenheim","Germany",1.176,0.14,0.14,0.07,0.09,4.574,GER_MAP,"Official Circuit","2002-Present")
AUT = Track("Austrian Grand Prix","Red Bull Ring","Spielberg","Austria",1.143,0.19,0.11,-0.07,-0.01,4.317,AUT_MAP,"Official Circuit","1996-Present")
ITA = Track("Italian Grand Prix","Autodromo Nazionale Monza","Monza","Italy",1.157,0.09,0.14,-0.23,0.19,5.794,ITA_MAP,"Official Circuit","2000-Present")
HUN = Track("Hungarian Grand Prix","Hungaroring","Mogyoród","Hungary",1.154,0.09,0.11,0.27,0.23,4.381,HUN_MAP,"Official Circuit","2003-Present")
TUR = Track("Turkish Grand Prix","Istanbul Park","Istanbul","Türkiye",1.197,0.27,0.17,0.94,0.07,5.337,TUR_MAP,"Official Circuit","2005-Present")
AZE = Track("Azerbaijan Grand Prix","Baku City Circuit","Baku","Azerbaijan",1.243,0.04,0.07,-0.64,0.01,6.004,AZE_MAP,"Official Circuit","2016-Present")
ABU = Track("Abu Dhabi Grand Prix","Yas Marina Circuit","Abu Dhabi","UAE",1.157,0.01,0.01,-0.34,0.17,5.554,ABU_MAP,"Official Circuit","2009-2020")
BHR = Track("Bahrain Grand Prix","Bahrain International Circuit","Sakhir","Bahrain",1.167,0.01,0.01,1.34,0.34,5.412,BHR_MAP,"Official Circuit","2004-Present")
AUS = Track("Australian Grand Prix","Albert Park Circuit","Melbourne","Australia",1.217,0.14,0.23,-0.54,-0.23,5.304,AUS_MAP,"Official Circuit","1996-2020")
SIN = Track("Singapore Grand Prix","Marina Bay Street Circuit","Singapore","Singapore",1.171,0.31,0.21,-0.43,0.27,5.074,SIN_MAP,"Official Circuit","2008-2012")
MAL = Track("Malaysian Grand Prix","Sepang International Circuit","Sepang","Malaysia",1.157,0.34,0.34,1.23,0.37,5.543,MAL_MAP,"Official Circuit","1999-Present")
CHN = Track("Chinese Grand Prix","Shanghai International Circuit","Shanghai","China",1.237,0.14,0.14,-0.17,-0.41,5.451,CHN_MAP,"Official Circuit","2004-Present")
JPN = Track("Japanese Grand Prix","Suzuka International Racing Course","Suzuka","Japan",1.243,0.14,0.27,1.01,-0.34,5.807,JPN_MAP,"Official Circuit","2003-Present")
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
POR = Track("Portuguese Grand Prix","Autódromo Internacional do Algarve","Portimão","Portugal",1.187,0.11,0.19,-0.19,0.14,4.654,POR_MAP,"Official Circuit","2008-Present")
JER = Track("Andalusian Grand Prix","Circuito de Jerez-Ángel Nieto","Jerez","Spain",1.164,0.07,0.11,0.89,0.29,4.427,JER_MAP,"Official Circuit","1992-Present")
IMO = Track("Emilia Romagna Grand Prix","Autodromo Enzo e Dino Ferrari","Imola","Italy",1.191,0.14,0.17,0.21,0.07,4.909,IMO_MAP,"Official Circuit","2008-Present")
MUG = Track("Tuscan Grand Prix","Mugello Circuit","Scarperia","Italy",1.167,0.11,0.14,1.07,0.21,5.243,MUG_MAP,"Official Circuit","1974-Present")
BRH = Track("Brands Hatch Grand Prix","Brands Hatch","West Kingsdown","United Kingdom",1.199,0.23,0.23,0.47,-0.19,4.207,BRH_MAP,"Official Circuit","1976-1987")
NOR = Track("Eifel Grand Prix","Nürburgring Nordschleife","Nürburg","Germany",1.127,0.34,0.37,0.54,-0.29,22.834,NOR_MAP,"Official Circuit","1967-1982")
LMS = Track("Le Mans Grand Prix","Circuit de la Sarthe","Le Mans","France",1.189,0.19,0.23,-0.14,-0.04,13.627,LMS_MAP,"Official Circuit","2018-Present")
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
IRL = Track("Irish Grand Prix","Circuit of Ross Lake","Moycullen","Ireland",1.231,0.37,0.37,0.61,-0.27,25.540,IRL_MAP,"Custom Made Circuit","1978-Present")
SCO = Track("Scottish Grand Prix","Edinburgh Street Circuit","Edinburgh","Scotland",1.227,0.29,0.31,-0.27,-0.23,13.100,SCO_MAP,"Custom Made Circuit","1978-Present")
ANT = Track("Mediterranean Grand Prix","Antalya Street Circuit","Antalya","Türkiye",1.174,0.07,0.11,-0.34,0.34,5.210,ANT_MAP,"Custom Made Circuit","1978-Present")
ABQ = Track("New Mexico Grand Prix","Rio Grande Valley Circuit","Los Lunas","USA",1.037,0.04,0.07,-0.11,0.37,44.100,ABQ_MAP,"Custom Made Circuit","1978-Present")
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
CIRCUITS = {
    "MON":MON,"ESP":ESP,"BRA":BRA, # Weather Set To April (Official Tracks)
    "MEX":MEX,"USA":USA,"CAN":CAN, # Weather Set To May (Official Tracks)
    "GBR":GBR,"NET":NET,"BEL":BEL,"FRA":FRA, # Weather Set To June (Official Tracks)
    "GER":GER,"AUT":AUT,"ITA":ITA,"HUN":HUN, # Weather Set To July (Official Tracks)
    "TUR":TUR,"AZE":AZE,"ABU":ABU, # Weather Set To September (Official Tracks)
    "BHR":BHR,"AUS":AUS,"SIN":SIN, # Weather Set To October (Official Tracks)
    "MAL":MAL,"CHN":CHN,"JPN":JPN, # Weather Set To November (Official Tracks)
    "IRL":IRL,"SCO":SCO,"ANT":ANT,"ABQ":ABQ, # User Created Custom Tracks
    "POR":POR, # Weather Set To General (Official Tracks)
    "JER":JER, # Weather Set To General (Official Tracks)
    "IMO":IMO, # Weather Set To General (Official Tracks)
    "MUG":MUG, # Weather Set To General (Official Tracks)
    "BRH":BRH, # Weather Set To General (Official Tracks)
    "NOR":NOR, # Weather Set To General (Official Tracks)
    "LMS":LMS, # Weather Set To General (Official Tracks)
}
track_list = list(CIRCUITS.values())
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
RUN_STAMP = datetime.now().strftime("%Y%m%d-%H%M")
def get_venue_tag(track):
    official = [code for code,t in CIRCUITS.items() if t.status == "Official Circuit"]
    custom = [code for code,t in CIRCUITS.items() if t.status != "Official Circuit"]
    code = next((k for k,v in CIRCUITS.items() if v is track),CIRCUIT)
    if code in official:
        return f"R{official.index(code)+1:02d}",code
    if code in custom:
        return f"EX{custom.index(code)+1:02d}",code
    return "EX00",code
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
RUBBER = "Authentic"
DT = PHY.DT
VENUE = CIRCUITS.get(CIRCUIT) or next((t for t in track_list if CIRCUIT in (t.country,t.city,t.GP)),None)
if VENUE is None:
    raise ValueError(f"Unknown circuit: {CIRCUIT}")
MODE = STINT
if MODE == "Qualifying":
    LAPS = REG.SPORT.QUALI_LAPS
else:
    LAPS = VENUE.target_lap
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
def generate_weather_seq(track,total_laps,base_wetness=0.0):
    sequence = []
    current_wetness = base_wetness
    laps_generated = 0
    while laps_generated < total_laps:
        interval = random.randint(CAL.WEATHER.GEN_MIN_LAPS,CAL.WEATHER.GEN_MAX_LAPS)
        if random.random() < track.rain_prob:
            intensity = random.uniform(CAL.WEATHER.MIN_WETTING,track.volatility*CAL.WEATHER.WETTING_VOL_SCALE)
            target_wetness = current_wetness+intensity
        else:
            drying = random.uniform(CAL.WEATHER.MIN_DRYING,track.volatility*CAL.WEATHER.DRYING_VOL_SCALE)
            target_wetness = current_wetness-drying
        target_wetness = max(0.0,min(1.0,target_wetness))
        for step in range(1,interval+1):
            if laps_generated >= total_laps:
                break
            progress = step/interval
            interpolated_wetness = current_wetness+(target_wetness-current_wetness)*progress
            sequence.append(round(interpolated_wetness,3))
            laps_generated += 1
        current_wetness = target_wetness
    if SURFACE == "Authentic":
        return sequence
    elif SURFACE == "Dry":
        return [CAL.WEATHER.MEAN_DRY]*total_laps
    elif SURFACE == "Wet":
        return [CAL.WEATHER.MEAN_WET]*total_laps
    elif SURFACE == "Extreme Wet":
        return [CAL.WEATHER.MEAN_EXTREME_WET]*total_laps
WEATHER = generate_weather_seq(VENUE,LAPS)
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
class Fuel:
    def __init__(self,constructor,fuel_density,energy_density):
        self.constructor = constructor
        self.fuel_density = fuel_density
        self.energy_density = energy_density
FUEL = Fuel(REG.FUEL.SUPPLIER,REG.FUEL.DENSITY,REG.FUEL.ENERGY_DENSITY)
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
class Tire:
    def __init__(self,constructor,design,spec,mass,diameter,base_pressure,load_eff,rolling_res,friction_coeff,heat_rate,durability):
        self.constructor = constructor
        self.design = design
        self.spec = spec
        self.mass = round(mass*4,2)
        self.diameter = diameter
        self.base_pressure = base_pressure
        self.load_eff = load_eff
        self.rolling_res = rolling_res
        self.friction_coeff = friction_coeff
        self.heat_rate = heat_rate
        self.durability = durability
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.rotational_inertia = round(self.mass*((self.diameter/2)**2+(self.diameter*REG.TIRE.RIM_RATIO/2)**2)*0.5,3)
        self.wear_rate = (100-self.durability)/CAL.TIRE.WEAR_RATE_DIV
        self.wear = 0.0
        self.heat_index = CAL.TIRE.PREHEAT
        self.temp_state = "Cold"
C1 = Tire(REG.TIRE.SUPPLIER,REG.TIRE.DRY_SPEC,REG.TIRE.DRY_LABELS[0],REG.TIRE.MASS,REG.TIRE.DIAMETER,REG.TIRE.BASE_PRESSURE,*REG.TIRE.SOFT_SPECS)
C2 = Tire(REG.TIRE.SUPPLIER,REG.TIRE.DRY_SPEC,REG.TIRE.DRY_LABELS[1],REG.TIRE.MASS,REG.TIRE.DIAMETER,REG.TIRE.BASE_PRESSURE,*REG.TIRE.HARD_SPECS)
C3 = Tire(REG.TIRE.SUPPLIER,REG.TIRE.WET_SPEC,REG.TIRE.WET_LABELS[0],REG.TIRE.MASS,REG.TIRE.DIAMETER,REG.TIRE.BASE_PRESSURE,*REG.TIRE.INTER_SPECS)
C4 = Tire(REG.TIRE.SUPPLIER,REG.TIRE.WET_SPEC,REG.TIRE.WET_LABELS[1],REG.TIRE.MASS,REG.TIRE.DIAMETER,REG.TIRE.BASE_PRESSURE,*REG.TIRE.WET_SPECS)
compound_list = [C1,C2,C3,C4]
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
class Brakes:
    def __init__(self,constructor,material,mass,radius,area,pressure_ratio,front_bias,friction_coeff,cooling_eff,specific_heat,reliability):
        self.constructor = constructor
        self.material = material
        self.mass = round(mass*4,2)
        self.radius = radius
        self.area = area
        self.pressure = round(REG.BRAKE.MAX_LINE_PRESSURE*pressure_ratio,3)
        self.front_bias = front_bias
        self.friction_coeff = friction_coeff
        self.cooling_eff = cooling_eff
        self.specific_heat = specific_heat
        self.reliability = reliability
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.health = 100.0
        self.deg_rate = (100.0/self.reliability)/CAL.WEAR.DEG_RATE_DIV
        self.temp = CAL.BRAKE.PREHEAT_TEMP
class Transmission:
    def __init__(self,constructor,structure,alignment,gear_count,mass,mech_eff,reliability):
        self.constructor = constructor
        self.structure = structure
        self.config = "Balanced"
        self.alignment = alignment
        self.gear_count = gear_count
        self.mass = mass
        self.mech_eff = mech_eff
        self.reliability = reliability
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.health = 100.0
        self.deg_rate = (100.0/self.reliability)/CAL.WEAR.DEG_RATE_DIV
        if self.structure == "Top Speed":
            self.base_final_drive = CAL.POWERTRAIN.FINAL_DRIVE_BASE-(CAL.POWERTRAIN.FINAL_DRIVE_STEP/2)
        elif self.structure == "Acceleration":
            self.base_final_drive = CAL.POWERTRAIN.FINAL_DRIVE_BASE+(CAL.POWERTRAIN.FINAL_DRIVE_STEP/2)
        else:
            self.base_final_drive = CAL.POWERTRAIN.FINAL_DRIVE_BASE
        self.final_drive = self.base_final_drive
class Engine:
    def __init__(self,constructor,config,displacement,bank_angle,mass,torque,max_RPM,idle_RPM,mech_eff,thermal_eff,reliability):
        self.constructor = constructor
        self.config = config
        self.displacement = displacement
        self.bank_angle = bank_angle
        self.mass = mass
        self.torque = torque
        self.max_RPM = max_RPM
        self.idle_RPM = idle_RPM
        self.mech_eff = mech_eff
        self.thermal_eff = thermal_eff
        self.reliability = reliability
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.health = 100.0
        self.deg_rate = (100.0/self.reliability)/CAL.WEAR.DEG_RATE_DIV
        self.peak_RPM = self.get_peak_RPM()
    def get_base_torque(self,RPM):
        peak_torque_rpm = self.max_RPM*CAL.POWERTRAIN.TQ_PEAK_RPM_MULT
        x = RPM/peak_torque_rpm
        torque = self.torque*(CAL.POWERTRAIN.TQ_BASE_MULT*x-CAL.POWERTRAIN.TQ_QUAD_MULT*(x**2))
        if RPM > peak_torque_rpm:
            drop = (RPM-peak_torque_rpm)/(self.max_RPM-peak_torque_rpm)
            torque *= (1.0-CAL.POWERTRAIN.TQ_DROP_RATE*(drop**CAL.POWERTRAIN.TQ_DROP_EXP))
        return max(torque,0.0)
    def get_peak_RPM(self):
        peak_RPM = self.idle_RPM
        best_power = 0.0
        step = CAL.POWERTRAIN.PEAK_RPM_STEP
        RPM = self.idle_RPM
        while RPM <= self.max_RPM:
            torque = self.get_base_torque(RPM)*self.mech_eff
            power = torque*RPM*2*math.pi/PHY.FIXED_VELOCITY_TO_RPM_CONVERSION_MULTIPLIER
            if power > best_power:
                best_power = power
                peak_RPM = RPM
            RPM += step
        return peak_RPM
class Tank:
    def __init__(self,constructor,material,fuel,capacity_L,current_volume_L):
        self.constructor = constructor
        self.material = material
        self.fuel = fuel
        self.capacity = round(capacity_L/PHY.FIXED_LITER_TO_CUBIC_METER_CONVERSION_MULTIPLIER,6)
        self.current_volume = round(current_volume_L/PHY.FIXED_LITER_TO_CUBIC_METER_CONVERSION_MULTIPLIER,6)
        self.dry_mass = REG.FUEL.TANK_MASS
    @property
    def mass(self):
        return round((self.fuel.fuel_density*self.current_volume)+self.dry_mass,4)
TANK = Tank(REG.FUEL.TANK_SUPPLIER,"Rubber",FUEL,REG.FUEL.TANK_VOLUME,REG.FUEL.EMPTY_VOLUME)
class Chassis:
    def __init__(self,constructor,mass,weight_dist_front,
                 wheelbase,length,width,track_width,track_height,
                 front_wing,rear_wing,chassis,bodywork,skirts,venturi,
                 reliability):
        self.constructor = constructor
        self.mass = mass
        self.weight_dist_front = weight_dist_front
        self.wheelbase = wheelbase
        self.length = length
        self.width = width
        self.track_width = track_width
        self.track_height = track_height
        self.ride_height_front = CAL.AERO.SUSP_FRH_CENTER
        self.ride_height_rear = CAL.AERO.SUSP_RRH_CENTER
        self.spring_coeff = CAL.AERO.SUSP_SPRING_CENTER
        self.front_wing_rating = round((CAL.SIM.CLOSE_COMP*(REG.CHASSIS.RATING_RANGE[1]-REG.CHASSIS.RATING_RANGE[0])*(CAL.AERO.BASELINE_FLOOR+(1.0-CAL.AERO.BASELINE_FLOOR)*((front_wing-REG.CHASSIS.RATING_RANGE[0])/(REG.CHASSIS.RATING_RANGE[1]-REG.CHASSIS.RATING_RANGE[0]))))/CAL.AERO.FW_RESISTANCE,4)
        self.rear_wing_rating = round((CAL.SIM.CLOSE_COMP*(REG.CHASSIS.RATING_RANGE[1]-REG.CHASSIS.RATING_RANGE[0])*(CAL.AERO.BASELINE_FLOOR+(1.0-CAL.AERO.BASELINE_FLOOR)*((rear_wing-REG.CHASSIS.RATING_RANGE[0])/(REG.CHASSIS.RATING_RANGE[1]-REG.CHASSIS.RATING_RANGE[0]))))/CAL.AERO.RW_RESISTANCE,4)
        self.chassis_rating = CAL.SIM.CLOSE_COMP*(chassis-REG.CHASSIS.RATING_RANGE[0])
        self.bodywork = round((CAL.SIM.CLOSE_COMP*(REG.CHASSIS.RATING_RANGE[1]-bodywork))/CAL.AERO.BW_RESISTANCE,4)
        self.ground_effect_rating = round((CAL.SIM.CLOSE_COMP*(REG.CHASSIS.RATING_RANGE[1]-REG.CHASSIS.RATING_RANGE[0])*((CAL.AERO.BASELINE_FLOOR+(1.0-CAL.AERO.BASELINE_FLOOR)*((skirts-REG.CHASSIS.RATING_RANGE[0])/(REG.CHASSIS.RATING_RANGE[1]-REG.CHASSIS.RATING_RANGE[0])))+(CAL.AERO.BASELINE_FLOOR+(1.0-CAL.AERO.BASELINE_FLOOR)*((venturi-REG.CHASSIS.RATING_RANGE[0])/(REG.CHASSIS.RATING_RANGE[1]-REG.CHASSIS.RATING_RANGE[0])))))/CAL.AERO.FLOOR_RESISTANCE,4)
        self.reliability = reliability
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.front_wing_health = 100.0
        self.val_fw = front_wing; self.val_rw = rear_wing; self.val_ch = chassis; self.val_bw = bodywork; self.val_sk = skirts; self.val_ve = venturi
        self.ride_height = round((self.ride_height_front+self.ride_height_rear)/2.0,4)
        self.static_rake_deg = round(math.degrees(math.atan((self.ride_height_rear-self.ride_height_front)/self.wheelbase)),4)
        self.damping_ratio = round(CAL.AERO.DAMPING_BASE+CAL.AERO.DAMPING_SCALE*(chassis-REG.CHASSIS.RATING_RANGE[0]),2)
        self.stall_height = round(CAL.AERO.STALL_HEIGHT_BASE-CAL.AERO.STALL_HEIGHT_SCALE*(venturi-REG.CHASSIS.RATING_RANGE[0]),4)
    @property
    def front_wing_downforce(self):
        return round(self.front_wing_rating*(self.front_wing_health/100.0),4)
    @property
    def rear_wing_downforce(self):
        flow_factor = (1-CAL.AERO.RW_FW_DEP)+(CAL.AERO.RW_FW_DEP*(self.front_wing_health/100.0))
        return round(self.rear_wing_rating*flow_factor,4)
    @property
    def ground_effect_downforce(self):
        flow_factor = (1-CAL.AERO.FLOOR_FW_DEP)+(CAL.AERO.FLOOR_FW_DEP*(self.front_wing_health/100.0))
        return round(self.ground_effect_rating*flow_factor,4)
    @property
    def chassis_downforce(self):
        return round(self.ground_effect_downforce+self.rear_wing_downforce+self.front_wing_downforce,4)
class Driver:
    def __init__(self,name,weight,nation,number,
                 pace,attack,defence,consistency,aggression,stamina,adaptability,wet,
                 shifting,smoothness,
                 entry_aggression,entry_tolerance,
                 balance_pref="Neutral"):
        self.name = name
        self.weight = round(max(weight+(REG.PERSONNEL.COCKPIT_MASS-REG.PERSONNEL.MAX_DRIVER_MASS),REG.PERSONNEL.COCKPIT_MASS),1)
        self.nation = nation
        self.number = number
        self.pace = pace
        self.attack = attack
        self.defence = defence
        self.consistency = consistency
        self.aggression = aggression
        self.stamina = stamina
        self.adaptability = adaptability
        self.wet = wet
        self.shifting = shifting
        self.smoothness = smoothness
        self.entry_aggression = entry_aggression
        self.entry_tolerance = entry_tolerance
        self.balance_pref = balance_pref
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.raw_weight = weight
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.braking_aggression = {"Poor":"Aggressive","Balanced":"Balanced","Elite":"Cautious"}[smoothness]
        self.exit_aggression = {"Poor":"Aggressive","Balanced":"Balanced","Elite":"Cautious"}[smoothness]
        self.throttle_aggression = {"Poor":"Aggressive","Balanced":"Balanced","Elite":"Cautious"}[smoothness]
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        rating_span = REG.PERSONNEL.DRIVER_RATING_RANGE[1]-REG.PERSONNEL.DRIVER_RATING_RANGE[0]
        pace_norm = (self.pace-REG.PERSONNEL.DRIVER_RATING_RANGE[0])/rating_span
        stamina_norm = (self.stamina-REG.PERSONNEL.DRIVER_RATING_RANGE[0])/rating_span
        adapt_norm = (self.adaptability-REG.PERSONNEL.DRIVER_RATING_RANGE[0])/rating_span
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.val_pace = CAL.DRIVER.MIN_PACE_EFF+(pace_norm*(1.0-CAL.DRIVER.MIN_PACE_EFF))
        self.val_consistency = (self.consistency-REG.PERSONNEL.DRIVER_RATING_RANGE[0])/rating_span
        self.val_aggression = (self.aggression-REG.PERSONNEL.DRIVER_RATING_RANGE[0])/rating_span
        self.val_attack = (self.attack-REG.PERSONNEL.DRIVER_RATING_RANGE[0])/rating_span
        self.val_defence = (self.defence-REG.PERSONNEL.DRIVER_RATING_RANGE[0])/rating_span
        self.val_stamina = CAL.DRIVER.FATIGUE_MULT_MAX-(stamina_norm*(CAL.DRIVER.FATIGUE_MULT_MAX-CAL.DRIVER.FATIGUE_MULT_MIN))
        self.val_adapt_norm = adapt_norm
        self.val_adaptability = CAL.DRIVER.PERCEPTION_MIN+(adapt_norm*(CAL.DRIVER.PERCEPTION_MAX-CAL.DRIVER.PERCEPTION_MIN))
        self.val_wet = CAL.SIM.WET_CLOSE_COMP*((self.wet-REG.PERSONNEL.DRIVER_RATING_RANGE[0])/rating_span)
        self.val_shifting = {"Short-Shifter":CAL.DRIVER.SHIFTING_MULTS[0],"Balanced":CAL.DRIVER.SHIFTING_MULTS[1],"Rev-Limiter":CAL.DRIVER.SHIFTING_MULTS[2]}[shifting]
        self.val_smoothness = {"Poor":CAL.DRIVER.SMOOTHNESS_MULTS[0],"Balanced":CAL.DRIVER.SMOOTHNESS_MULTS[1],"Elite":CAL.DRIVER.SMOOTHNESS_MULTS[2]}[smoothness]
        self.val_traction_smoothness = {"Poor":CAL.DRIVER.TRACTION_MULTS[0],"Balanced":CAL.DRIVER.TRACTION_MULTS[1],"Elite":CAL.DRIVER.TRACTION_MULTS[2]}[smoothness]
        self.val_entry_aggression = {"Cautious":CAL.DRIVER.ENTRY_AGG_MULTS[0],"Balanced":CAL.DRIVER.ENTRY_AGG_MULTS[1],"Aggressive":CAL.DRIVER.ENTRY_AGG_MULTS[2]}[entry_aggression]
        self.val_entry_tolerance = {"Cautious":CAL.DRIVER.ENTRY_TOL_MULTS[0],"Balanced":CAL.DRIVER.ENTRY_TOL_MULTS[1],"Aggressive":CAL.DRIVER.ENTRY_TOL_MULTS[2]}[entry_tolerance]
        self.val_balance_pref = {"Understeer":CAL.DRIVER.BAL_PREF_TARGETS[0],"Neutral":CAL.DRIVER.BAL_PREF_TARGETS[1],"Oversteer":CAL.DRIVER.BAL_PREF_TARGETS[2]}[balance_pref]
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.val_braking_aggression = {"Cautious":CAL.DRIVER.BRAKE_AGG_MULTS[0],"Balanced":CAL.DRIVER.BRAKE_AGG_MULTS[1],"Aggressive":CAL.DRIVER.BRAKE_AGG_MULTS[2]}[self.braking_aggression]
        self.val_exit_aggression = {"Cautious":CAL.DRIVER.EXIT_AGG_MULTS[0],"Balanced":CAL.DRIVER.EXIT_AGG_MULTS[1],"Aggressive":CAL.DRIVER.EXIT_AGG_MULTS[2]}[self.exit_aggression]
        self.val_throttle_aggression = {"Cautious":CAL.DRIVER.THROTTLE_AGG_MULTS[0],"Balanced":CAL.DRIVER.THROTTLE_AGG_MULTS[1],"Aggressive":CAL.DRIVER.THROTTLE_AGG_MULTS[2]}[self.throttle_aggression]
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.fatigue = 0.0
        self.confidence = 0.0
        self.perceived_mu = 0.0
        self.active_mistake_timer = 0.0
        self.lap_mistakes = 0
        self.lap_minor_mistakes = 0
        self.lap_offtrack = False
        self.incidents = {"gear":0,"l1":0,"l2":0,"l3":0,"l4":0,"l5":0,"lapse":0}
    def reset_state(self,initial_mu):
        self.fatigue = 0.0
        self.confidence = 0.0
        self.perceived_mu = initial_mu
        self.active_mistake_timer = 0.0
        self.lap_mistakes = 0
        self.lap_minor_mistakes = 0
        self.lap_offtrack = False
        self.incidents = {"gear":0,"l1":0,"l2":0,"l3":0,"l4":0,"l5":0,"lapse":0}
    def update_fatigue(self,neck_g,vertical_g,dt_step):
        g_strain = max(0.0,neck_g-CAL.DRIVER.FATIGUE_NECK_G)+(max(0.0,vertical_g-CAL.DRIVER.FATIGUE_VERT_G)*CAL.DRIVER.FATIGUE_PORP_WEIGHT)
        self.fatigue = min(1.0,self.fatigue+(g_strain*self.val_stamina*CAL.DRIVER.FATIGUE_BASE_RATE*dt_step))
    def update_confidence(self,delta):
        self.confidence = max(CAL.DRIVER.CONF_MIN,min(CAL.DRIVER.CONF_MAX,self.confidence+delta))
    def apply_lap_confidence(self):
        if self.lap_mistakes == 0:
            if self.lap_minor_mistakes == 0:
                rebound = (abs(self.confidence)*CAL.DRIVER.CONF_REBOUND_RATE) if self.confidence < 0.0 else 0.0
                self.update_confidence(CAL.DRIVER.CONF_CLEAN_GAIN+rebound)
            elif self.lap_minor_mistakes <= CAL.DRIVER.CONF_MINOR_MAX:
                rebound = (abs(self.confidence)*CAL.DRIVER.CONF_REBOUND_RATE*CAL.DRIVER.CONF_MINOR_RECOV_MULT) if self.confidence < 0.0 else 0.0
                self.update_confidence((CAL.DRIVER.CONF_CLEAN_GAIN*CAL.DRIVER.CONF_MINOR_RECOV_MULT)+rebound)
        elif self.lap_mistakes >= CAL.DRIVER.CONF_MAJOR_PEN_MIN:
            self.update_confidence(-CAL.DRIVER.CONF_MISTAKE_DROP)
    def update_perception(self,real_mu,handling_balance=0.0):
        mismatch = self.get_balance_mismatch(handling_balance)
        eff_alpha = self.val_adaptability/(1.0+(mismatch*CAL.DRIVER.BAL_PERCEP_PEN))
        self.perceived_mu += eff_alpha*(real_mu-self.perceived_mu)
    def get_effective_pace_multiplier(self,handling_balance=0.0):
        conf_bonus = self.confidence*CAL.DRIVER.CONF_PACE_SCALE
        fatigue_drop = self.fatigue*CAL.DRIVER.FATIGUE_PACE_PEN
        balance_drop = min(CAL.DRIVER.BAL_PACE_MAX_PEN,self.get_balance_mismatch(handling_balance)*CAL.DRIVER.BAL_PACE_SENSE)
        return round(max(CAL.DRIVER.MIN_PACE_EFF-CAL.DRIVER.BAL_PACE_MAX_PEN,self.val_pace+conf_bonus-fatigue_drop-balance_drop),4)
    def get_balance_mismatch(self,handling_balance):
        raw_mismatch = abs(handling_balance-self.val_balance_pref)
        adapt_shield = 1.0-(self.val_adapt_norm*CAL.DRIVER.BAL_ADAPT_SHIELD)
        return round(max(0.0,raw_mismatch-CAL.DRIVER.BAL_COMFORT_ZONE)*adapt_shield,4)
    def get_oversteer_shock(self,handling_balance):
        raw_shock = max(0.0,handling_balance-self.val_balance_pref)
        adapt_shield = 1.0-(self.val_adapt_norm*CAL.DRIVER.BAL_ADAPT_SHIELD)
        return round(max(0.0,raw_shock-CAL.DRIVER.BAL_COMFORT_ZONE)*adapt_shield,4)
class Crew:
    def __init__(self,brand,name,status,
                 team_principal_name,team_principal_nation,team_principal_leadership,team_principal_political_clout,team_principal_financial_acumen,team_principal_crisis_management,
                 chief_engineer_name,chief_engineer_nation,chief_engineer_mechanical_ingenuity,chief_engineer_reliability_focus,chief_engineer_chassis_rigidity,chief_engineer_resource_allocation,
                 chief_aerodynamicist_name,chief_aerodynamicist_nation,chief_aerodynamicist_wind_tunnel_mastery,chief_aerodynamicist_drag_reduction,chief_aerodynamicist_ground_effect_tuning,chief_aerodynamicist_cooling_integration,
                 sporting_director_name,sporting_director_nation,sporting_director_pit_crew_discipline,sporting_director_session_strategy):
        self.brand = brand
        self.name = name
        self.status = status
        self.team_principal_name = team_principal_name
        self.team_principal_nation = team_principal_nation
        self.team_principal_leadership = team_principal_leadership
        self.team_principal_political_clout = team_principal_political_clout
        self.team_principal_financial_acumen = team_principal_financial_acumen
        self.team_principal_crisis_management = team_principal_crisis_management
        self.chief_engineer_name = chief_engineer_name
        self.chief_engineer_nation = chief_engineer_nation
        self.chief_engineer_mechanical_ingenuity = chief_engineer_mechanical_ingenuity
        self.chief_engineer_reliability_focus = chief_engineer_reliability_focus
        self.chief_engineer_chassis_rigidity = chief_engineer_chassis_rigidity
        self.chief_engineer_resource_allocation = chief_engineer_resource_allocation
        self.chief_aerodynamicist_name = chief_aerodynamicist_name
        self.chief_aerodynamicist_nation = chief_aerodynamicist_nation
        self.chief_aerodynamicist_wind_tunnel_mastery = chief_aerodynamicist_wind_tunnel_mastery
        self.chief_aerodynamicist_drag_reduction = chief_aerodynamicist_drag_reduction
        self.chief_aerodynamicist_ground_effect_tuning = chief_aerodynamicist_ground_effect_tuning
        self.chief_aerodynamicist_cooling_integration = chief_aerodynamicist_cooling_integration
        self.sporting_director_name = sporting_director_name
        self.sporting_director_nation = sporting_director_nation
        self.sporting_director_pit_crew_discipline = sporting_director_pit_crew_discipline
        self.sporting_director_session_strategy = sporting_director_session_strategy
        self.spare_front_wings = REG.CHASSIS.WEEKEND_SPARE_WINGS
class Car:
    def __init__(self,constructor,crew,driver,chassis,tank,engine,transmission,brakes,tire,weather_seq):
        self.constructor = constructor
        self.crew = crew
        self.driver = driver
        self.chassis = copy.deepcopy(chassis)
        self.tank = copy.deepcopy(tank)
        self.engine = copy.deepcopy(engine)
        self.transmission = copy.deepcopy(transmission)
        self.brakes = copy.deepcopy(brakes)
        self.tire = copy.deepcopy(tire)
        self.weather_seq = list(weather_seq)
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.dry_mass = round(self.tire.mass+self.tank.dry_mass+self.brakes.mass+self.transmission.mass+self.engine.mass+self.chassis.mass+self.driver.weight,1)
        self.frontal_area = round(self.chassis.width*self.chassis.track_height,2)
        self.undertray_area = round(self.chassis.wheelbase*self.chassis.track_width,2)
        if self.engine.bank_angle == REG.ENGINE.BANK_ANGLE_OPTIONS[1]:
            self.CoG_height = REG.CHASSIS.COG_HEIGHT_OPTIONS[0]
        elif self.engine.bank_angle == REG.ENGINE.BANK_ANGLE_OPTIONS[0]:
            self.CoG_height = REG.CHASSIS.COG_HEIGHT_OPTIONS[1]
        self.current_lap = 1
        self.current_lap_time = 0.0
        self.current_lap_dist = 0.0
        self.current_gear = 1
        self.build_track_gearbox(VENUE,self.weather_seq)
        self.gear_ratios,self.shift_RPM = self.optimize_gearbox()
        self.speed = 0.0
        self.status = "Running"
        self.handling_balance = 0.0
        self.driving_mode = 200
        self.engine_mode = 1
        self.chassis_mode = 1
        self.pit_call = False
        self.planned_pit_compound = None
        self.tire_alloc = None
        self.session_mode = None
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.aero_drag_mult = 1.0
        self.aero_df_mult = 1.0
        self.dirty_air_factor = 0.0
        self.used_tires = []
        # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
        self.drag_setup,self.downforce_setup = self.build_track_setup(VENUE,self.weather_seq)
        self.build_track_suspension(VENUE,self.weather_seq)
    @property
    def mass(self):
        return self.dry_mass+(self.tank.fuel.fuel_density*self.tank.current_volume)
    @property
    def effective_mass(self):
        r = self.tire.diameter*0.5
        return self.dry_mass+(self.tank.fuel.fuel_density*self.tank.current_volume)+(self.tire.rotational_inertia/(r*r))
    def build_track_setup(self,track,weather_seq=None):
        r_min,r_max = REG.PERSONNEL.CREW_RATING_RANGE
        span = max(1,r_max-r_min)
        wt_n = max(0.0,min(1.0,(self.crew.chief_aerodynamicist_wind_tunnel_mastery-r_min)/span))
        dr_n = max(0.0,min(1.0,(self.crew.chief_aerodynamicist_drag_reduction-r_min)/span))
        ge_n = max(0.0,min(1.0,(self.crew.chief_aerodynamicist_ground_effect_tuning-r_min)/span))
        mi_n = max(0.0,min(1.0,(self.crew.chief_engineer_mechanical_ingenuity-r_min)/span))
        wet_avg = (sum(weather_seq)/len(weather_seq)) if weather_seq else 0.0
        wet_shift = min(CAL.AERO.SETUP_WET_SHIFT_MAX,wet_avg*CAL.AERO.SETUP_WET_SHIFT_SCALE)
        ideal_wing = CAL.AERO.SETUP_WING_CENTER+(track.aero_index*CAL.AERO.SETUP_WING_SPAN)+wet_shift
        accuracy = (CAL.AERO.SETUP_WT_WEIGHT*wt_n)+(CAL.AERO.SETUP_MI_WEIGHT*mi_n)
        sigma = (1.0-accuracy)*CAL.AERO.SETUP_ERR_SIGMA
        err = max(-CAL.AERO.SETUP_ERR_CLIP,min(CAL.AERO.SETUP_ERR_CLIP,random.gauss(0.0,sigma))) if sigma > 0.0 else 0.0
        chosen_wing = ideal_wing+err
        drag_eff = (0.5-dr_n)*CAL.AERO.SETUP_DRAG_EFF_SPAN
        df_eff = (ge_n-0.5)*CAL.AERO.SETUP_DF_EFF_SPAN
        lo,hi = REG.CHASSIS.MIN_SETUP,REG.CHASSIS.MAX_SETUP
        return round(max(lo,min(hi,chosen_wing+drag_eff)),4),round(max(lo,min(hi,chosen_wing+df_eff)),4)
    def build_track_suspension(self,track,weather_seq=None):
        r_min,r_max = REG.PERSONNEL.CREW_RATING_RANGE
        span = max(1,r_max-r_min)
        cr_n = max(0.0,min(1.0,(self.crew.chief_engineer_chassis_rigidity-r_min)/span))
        mi_n = max(0.0,min(1.0,(self.crew.chief_engineer_mechanical_ingenuity-r_min)/span))
        ge_n = max(0.0,min(1.0,(self.crew.chief_aerodynamicist_ground_effect_tuning-r_min)/span))
        wet_avg = (sum(weather_seq)/len(weather_seq)) if weather_seq else 0.0
        rh_track = -track.aero_index*CAL.AERO.SUSP_RH_SPAN
        rh_wet = min(CAL.AERO.SUSP_RH_WET_MAX,wet_avg*CAL.AERO.SUSP_RH_WET_SCALE)
        rake_dir = {"Understeer":-1.0,"Neutral":0.0,"Oversteer":1.0}[self.driver.balance_pref]
        rake_pref = rake_dir*CAL.AERO.SUSP_RAKE_PREF_SHIFT
        ge_rake = (ge_n-0.5)*CAL.AERO.SUSP_GE_RAKE_SPAN
        rh_acc = (CAL.AERO.SUSP_GE_WEIGHT*ge_n)+(CAL.AERO.SUSP_CR_WEIGHT*cr_n)
        rh_sigma = (1.0-rh_acc)*CAL.AERO.SUSP_RH_ERR_SIGMA
        frh_err = max(-CAL.AERO.SUSP_RH_ERR_CLIP,min(CAL.AERO.SUSP_RH_ERR_CLIP,random.gauss(0.0,rh_sigma))) if rh_sigma > 0.0 else 0.0
        rrh_err = max(-CAL.AERO.SUSP_RH_ERR_CLIP,min(CAL.AERO.SUSP_RH_ERR_CLIP,random.gauss(0.0,rh_sigma))) if rh_sigma > 0.0 else 0.0
        f_lo,f_hi = REG.CHASSIS.FRH_RANGE
        r_lo,r_hi = REG.CHASSIS.RRH_RANGE
        frh = CAL.AERO.SUSP_FRH_CENTER+rh_track+rh_wet-rake_pref-ge_rake+frh_err
        rrh = CAL.AERO.SUSP_RRH_CENTER+rh_track+rh_wet+rake_pref+ge_rake+rrh_err
        self.chassis.ride_height_front = round(max(f_lo,min(f_hi,frh)),4)
        self.chassis.ride_height_rear = round(max(r_lo,min(r_hi,rrh)),4)
        self.chassis.ride_height = round((self.chassis.ride_height_front+self.chassis.ride_height_rear)/2.0,4)
        self.chassis.static_rake_deg = round(math.degrees(math.atan((self.chassis.ride_height_rear-self.chassis.ride_height_front)/self.chassis.wheelbase)),4)
        sp_track = -track.aero_index*CAL.AERO.SUSP_SPRING_SPAN
        sp_wet = -min(CAL.AERO.SUSP_SPRING_WET_MAX,wet_avg*CAL.AERO.SUSP_SPRING_WET_SCALE)
        sp_acc = (CAL.AERO.SUSP_SP_CR_WEIGHT*cr_n)+(CAL.AERO.SUSP_SP_MI_WEIGHT*mi_n)
        sp_sigma = (1.0-sp_acc)*CAL.AERO.SUSP_SPRING_ERR_SIGMA
        sp_err = max(-CAL.AERO.SUSP_SPRING_ERR_CLIP,min(CAL.AERO.SUSP_SPRING_ERR_CLIP,random.gauss(0.0,sp_sigma))) if sp_sigma > 0.0 else 0.0
        s_lo,s_hi = REG.CHASSIS.SPRING_RANGE
        self.chassis.spring_coeff = round(max(s_lo,min(s_hi,CAL.AERO.SUSP_SPRING_CENTER+sp_track+sp_wet+sp_err)),1)
    def build_track_gearbox(self,track,weather_seq=None):
        r_min,r_max = REG.PERSONNEL.CREW_RATING_RANGE
        span = max(1,r_max-r_min)
        mi_n = max(0.0,min(1.0,(self.crew.chief_engineer_mechanical_ingenuity-r_min)/span))
        ra_n = max(0.0,min(1.0,(self.crew.chief_engineer_resource_allocation-r_min)/span))
        wet_avg = (sum(weather_seq)/len(weather_seq)) if weather_seq else 0.0
        wet_shift = min(CAL.POWERTRAIN.GEAR_WET_SHIFT_MAX,wet_avg*CAL.POWERTRAIN.GEAR_WET_SHIFT_SCALE)
        step = CAL.POWERTRAIN.FINAL_DRIVE_STEP
        ideal_offset = (track.aero_index*step)+wet_shift
        accuracy = (CAL.POWERTRAIN.GEAR_MI_WEIGHT*mi_n)+(CAL.POWERTRAIN.GEAR_RA_WEIGHT*ra_n)
        sigma = (1.0-accuracy)*CAL.POWERTRAIN.GEAR_ERR_SIGMA
        err = max(-CAL.POWERTRAIN.GEAR_ERR_CLIP,min(CAL.POWERTRAIN.GEAR_ERR_CLIP,random.gauss(0.0,sigma))) if sigma > 0.0 else 0.0
        offset = max(-step,min(step,ideal_offset+err))
        self.transmission.final_drive = round(self.transmission.base_final_drive+offset,4)
        self.transmission.config = "Top Speed" if offset <= -CAL.POWERTRAIN.GEAR_CONFIG_THRESH else ("Acceleration" if offset >= CAL.POWERTRAIN.GEAR_CONFIG_THRESH else "Balanced")
    def set_driving_mode(self,mode_code,announce=False):
        mode_table = {
            100: (0,0,"Full Attack"),
            101: (0,1,"Engine Attack"),
            102: (1,0,"Apex Attack"),
            200: (1,1,"Standard"),
            300: (2,2,"Full Conserve"),
            301: (2,1,"Engine Conserve"),
            302: (1,2,"Apex Conserve")
        }
        if mode_code not in mode_table:
            raise ValueError(f"Invalid driving mode: {mode_code}")
        changed = self.driving_mode != mode_code
        self.driving_mode = mode_code
        self.engine_mode,self.chassis_mode,mode_label = mode_table[mode_code]
        if announce and changed:
            print(f"📡 Lap {int(self.current_lap):02d} | {self.driver.name} {self.driver.number} ({self.constructor}) | Pitwall: Switch to Mode {mode_code} ({mode_label}).")
    def is_porpoising(self,track,V_km_h,Q=None,acc=None):
        if Q is None:
            velocity = V_km_h/_V_CONV
            Q = 0.5*track.air_density*(velocity**2)
        ch = self.chassis
        chassis_CL = (self.undertray_area/self.frontal_area)*ch.ground_effect_rating
        total_CL = (chassis_CL+ch.chassis_downforce)*self.downforce_setup
        max_downforce = Q*total_CL
        sp4 = ch.spring_coeff*4.0
        dive_pen = 0.0
        if acc is not None and acc < 0.0:
            wt = (self.mass*acc*self.CoG_height)/ch.wheelbase
            dive_pen = (-wt/(ch.spring_coeff*2.0))*0.5
        estimated_ride_height = ch.ride_height-((self.mass*_GF+max_downforce)/sp4)-dive_pen
        return estimated_ride_height <= ch.stall_height
    def optimize_gearbox(self):
        circle = math.pi*self.tire.diameter
        target_RPM = self.engine.max_RPM*CAL.POWERTRAIN.TARGET_RPM_MULT
        exponent = CAL.POWERTRAIN.GEAR_RATIO_EXP
        shift_RPM = self.engine.peak_RPM
        target_top_speed = (CAL.POWERTRAIN.TARGET_RPM_MULT*CAL.POWERTRAIN.TOP_SPEED_BASE)+(CAL.POWERTRAIN.FINAL_DRIVE_BASE-self.transmission.final_drive)*CAL.POWERTRAIN.FINAL_DRIVE_SPEED_MULT
        last_ratio = (target_RPM*circle)/(target_top_speed*PHY.FIXED_VELOCITY_TO_RPM_CONVERSION_MULTIPLIER*self.transmission.final_drive)
        last_ratio = min(max(last_ratio,REG.TRANS.LAST_RATIO_RANGE[0]),REG.TRANS.LAST_RATIO_RANGE[1])
        first_ratio = (self.engine.max_RPM*circle)/((CAL.POWERTRAIN.FIRST_GEAR_SPEED/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER)*PHY.FIXED_VELOCITY_TO_RPM_CONVERSION_MULTIPLIER*self.transmission.final_drive)
        first_ratio = min(max(first_ratio,REG.TRANS.FIRST_RATIO_RANGE[0]),REG.TRANS.FIRST_RATIO_RANGE[1])
        n = self.transmission.gear_count
        ratios = []
        for i in range(n):
            t = i/(n-1)
            ratio = first_ratio*(last_ratio/first_ratio)**(t**exponent)
            ratios.append(round(ratio,3))
        return ratios,round(shift_RPM,0)
    def init_strategy_profile(self):
        rating = self.crew.sporting_director_session_strategy
        r_min,r_max = REG.PERSONNEL.CREW_RATING_RANGE
        strat_norm = max(0.0,min(1.0,(rating-r_min)/(r_max-r_min)))
        strat_imp = 1.0-strat_norm
        self.strategy_lookahead = round(strat_norm*CAL.STRATEGY.WEATHER_LOOKAHEAD)
        self.strategy_hesitation_prob = round((strat_imp**CAL.STRATEGY.HESIT_EXP)*CAL.STRATEGY.MAX_HESIT_PROB,4)
        self.strategy_early_prob = round((strat_imp**CAL.STRATEGY.HESIT_EXP)*CAL.STRATEGY.MAX_EARLY_PROB,4)
        d_min,d_max = CAL.STRATEGY.DELAY_LAPS_RANGE
        self.strategy_max_delay_laps = max(d_min,round(d_min+(strat_imp*(d_max-d_min))))
        cliff_sigma = strat_imp*CAL.STRATEGY.CLIFF_BIAS_SIGMA
        raw_bias = random.gauss(0.0,cliff_sigma) if cliff_sigma > 0.0 else 0.0
        self.strategy_wear_bias = round(max(CAL.STRATEGY.CLIFF_BIAS_BOUNDS[0],min(CAL.STRATEGY.CLIFF_BIAS_BOUNDS[1],raw_bias)),3)
        self.strategy_delay_laps = 0
        self.strategy_delay_locked = False
        self.strategy_gamble_lock_until = 0
    def init_tire_allocation(self,mode):
        if mode == "Qualifying":
            alloc = REG.TIRE.QUALI_ALLOC
        elif mode == "Race":
            alloc = REG.TIRE.RACE_ALLOC
        else:
            alloc = REG.TIRE.FP_ALLOC
        self.tire_alloc = {"Soft":alloc[0],"Hard":alloc[1],"Intermediate":alloc[2],"Wet":alloc[3]}
        self.used_tires = []
    def pick_available_compound(self,preferred_spec,allow_used=False):
        if self.tire_alloc is None:
            return preferred_spec,False
        if self.tire_alloc.get(preferred_spec,0) > 0:
            return preferred_spec,False
        if allow_used:
            same_used = [t for t in self.used_tires if t.spec == preferred_spec and (1.0-(t.wear*CAL.TIRE.WEAR_MULT)) >= CAL.RACE.MIN_REUSABLE_TIRE_LIFE]
            if same_used:
                return min(same_used,key=lambda t:t.wear),True
        alt = None
        if preferred_spec in REG.TIRE.DRY_LABELS:
            alt = "Hard" if preferred_spec == "Soft" else "Soft"
        elif preferred_spec in REG.TIRE.WET_LABELS:
            alt = "Wet" if preferred_spec == "Intermediate" else "Intermediate"
        if alt is not None and self.tire_alloc.get(alt,0) > 0:
            return alt,False
        if allow_used and alt is not None:
            alt_used = [t for t in self.used_tires if t.spec == alt and (1.0-(t.wear*CAL.TIRE.WEAR_MULT)) >= CAL.RACE.MIN_REUSABLE_TIRE_LIFE]
            if alt_used:
                return min(alt_used,key=lambda t:t.wear),True
        return None,False
    def consume_tire_set(self,spec_or_tire,is_used=False,save_old=False):
        if save_old and self.tire is not None:
            old_copy = copy.deepcopy(self.tire)
            old_copy.heat_index = CAL.TIRE.PREHEAT
            old_copy.temp_state = "Cold"
            self.used_tires.append(old_copy)
        if is_used:
            if spec_or_tire in self.used_tires:
                self.used_tires.remove(spec_or_tire)
            self.tire = spec_or_tire
            self.tire.heat_index = CAL.TIRE.PREHEAT
            self.tire.temp_state = "Cold"
        else:
            for comp in compound_list:
                if comp.spec == spec_or_tire:
                    self.tire = copy.deepcopy(comp)
                    break
            self.tire.wear = 0.0
            self.tire.heat_index = CAL.TIRE.PREHEAT
            self.tire.temp_state = "Cold"
            if self.tire_alloc is not None and spec_or_tire in self.tire_alloc:
                self.tire_alloc[spec_or_tire] = max(0,self.tire_alloc[spec_or_tire]-1)
    def replace_front_wing(self):
        if self.chassis.front_wing_health >= 100.0:
            return False,False
        if self.crew.spare_front_wings > 0:
            self.crew.spare_front_wings -= 1
            self.chassis.front_wing_health = REG.CHASSIS.FW_HEALTH_STATES[0]
            return True,False
        if self.chassis.front_wing_health <= CAL.PIT.FW_PIT_THRESH:
            self.status = f"❌ Lap {int(self.current_lap):02d} | {self.driver.name!s} {self.driver.number!s} ({self.constructor!s}) | DNF: No Spare Front Wing Available"
            return False,True
        return False,False
    def garage_refresh(self):
        self.brakes.temp = CAL.BRAKE.PREHEAT_TEMP
        replaced,no_spare_dnf = self.replace_front_wing()
        if replaced:
            print(f"🔧 {self.driver.name} {self.driver.number} ({self.constructor}) | Garage: Front Wing Replaced ({self.crew.spare_front_wings} Spare Left)")
        self.speed = 0.0
        self.current_gear = 1
        self.shift_timer = 0.0
        self.current_lap = 1
        self.current_lap_dist = 0.0
        self.current_lap_time = 0.0
        self.lockup_compromise = False
        self.pit_call = False
        self.planned_pit_compound = None
        return not no_spare_dnf
    def apply_brakes(self,V_km_h,brake):
        br = self.brakes
        mu = self.apply_friction_coeff()
        v = V_km_h/_V_CONV
        total_tq = (br.pressure*brake*br.area)*br.radius*mu*2.0
        f_tq = total_tq*br.front_bias
        r_tq = total_tq-f_tq
        heat_in = (total_tq*(v/(self.tire.diameter*0.5)))*_B_HEAT_GEN if v > _MIN_V else 0.0
        cool = br.cooling_eff*(br.temp-_B_PREHEAT)*(1.0+(v*_B_CONV_COOL))
        nt = br.temp+((heat_in-cool)*DT)/(br.mass*br.specific_heat)
        br.temp = max(_B_PREHEAT,nt)
        return f_tq,r_tq,br.temp
    def apply_friction_coeff(self):
        br = self.brakes
        temp = br.temp
        if temp < _SM0:
            factor = _S1B+_S1S*(temp/_SM0)
        elif temp < _SM1:
            factor = _S2B+_S2S*((temp-_SM0)/(_SM1-_SM0))
        elif temp < _SM2:
            factor = _S3B-_S3S*((temp-_SM1)/(_SM2-_SM1))
        elif temp < _SM3:
            factor = _S4B-_S4S*((temp-_SM2)/(_SM3-_SM2))
        else:
            factor = _FB-_FS*((temp-_SM3)/(_SM3-_SM2))
            factor = max(factor,_FF)
        return br.friction_coeff*factor*(_WLB**((100.0-br.health)/_WLS))
    def get_tire_weather_mismatch(self):
        w = self.weather_seq[self.current_lap-1]
        dry_thresh = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/CAL.WEATHER.DRY_THRESH_DIV
        wet_thresh = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_EXTREME_WET)/2.0
        if self.tire.spec in REG.TIRE.DRY_LABELS:
            if w <= 0.0:
                return 0.0
            wgf = max(CAL.TIRE.SLICK_WET_GRIP_MIN,1.0-((w**CAL.TIRE.SLICK_WET_EXP)*CAL.TIRE.SLICK_WET_SCALE))
            return round(min(1.0,(1.0-wgf)/(1.0-CAL.TIRE.SLICK_WET_GRIP_MIN)),3)
        elif self.tire.spec == "Intermediate":
            if w < dry_thresh:
                return round(CAL.MISMATCH.INTER_DRY_MAX*((dry_thresh-w)/max(dry_thresh,1e-6)),3)
            elif w > wet_thresh:
                return round(min(CAL.MISMATCH.MAX_INTER_WET,CAL.MISMATCH.INTER_WET_BASE+((w-wet_thresh)/CAL.MISMATCH.INTER_WET_SPAN)*CAL.MISMATCH.INTER_WET_SCALE),3)
            return 0.0
        elif self.tire.spec == "Wet":
            if w < wet_thresh:
                return round(CAL.MISMATCH.WET_DRY_BASE+((wet_thresh-w)/max(wet_thresh,1e-6))*CAL.MISMATCH.WET_DRY_SCALE,3)
            return 0.0
        return 0.0
    def get_dynamic_pitch_and_heights(self,track,V_km_h,gear,RPM,throttle,brake,acc=None):
        velocity = V_km_h/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER
        Q = 0.5*track.air_density*(velocity**2)
        base_IGE = self.chassis.ground_effect_rating
        base_df = (((self.undertray_area/self.frontal_area)*base_IGE)+self.chassis.chassis_downforce)*self.downforce_setup*Q
        if acc is None:
            drag = Q*((self.frontal_area*CAL.AERO.BW_FRONT_CD)+((self.chassis.length/REG.CHASSIS.LENGTH_RANGE[1])*CAL.AERO.BW_REAR_CD)+self.chassis.bodywork)*self.drag_setup
            if throttle > 0.0:
                thrust = self.get_thrust(V_km_h,gear,RPM)*throttle
                acc = (thrust-drag)/self.effective_mass
            elif brake > 0.0:
                acc = -CAL.BRAKE.AVG_BRAKING_G*PHY.GF*brake
            else:
                acc = -drag/self.effective_mass
        weight_transfer = round((self.mass*acc*self.CoG_height)/self.chassis.wheelbase,1)
        front_aero_share = self.get_front_aero_share()
        df_front = base_df*front_aero_share
        df_rear = base_df*(1.0-front_aero_share)
        front_compression = (df_front-weight_transfer)/(self.chassis.spring_coeff*2.0)
        rear_compression = (df_rear+weight_transfer)/(self.chassis.spring_coeff*2.0)
        dyn_rh_front = max(self.chassis.ride_height_front-front_compression,REG.CHASSIS.SKID_BLOCK)
        dyn_rh_rear = max(self.chassis.ride_height_rear-rear_compression,REG.CHASSIS.SKID_BLOCK)
        dyn_rake_rad = math.atan((dyn_rh_rear-dyn_rh_front)/self.chassis.wheelbase)
        dyn_rake_deg = round(math.degrees(dyn_rake_rad),3)
        return dyn_rh_front,dyn_rh_rear,dyn_rake_deg
    def get_ride_height(self,track,V_km_h,acc=None):
        actual_downforce = self.get_downforce(track,V_km_h,acc=acc)
        compression = actual_downforce/(self.chassis.spring_coeff*4.0)
        estimated_ride_height = self.chassis.ride_height-compression
        estimated_ride_height = max(estimated_ride_height,self.chassis.stall_height)
        return round(estimated_ride_height,4)
    def get_ground_effect(self,track,V_km_h,Q=None):
        velocity = V_km_h/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER
        if Q is None:
            Q = 0.5*track.air_density*(velocity**2)
        base_CL = self.chassis.ground_effect_rating
        gear,rpm = self.get_gear_and_RPM(V_km_h)
        _,_,dyn_rake_deg = self.get_dynamic_pitch_and_heights(track,V_km_h,gear,rpm,0.0,0.0)
        rake_error = abs(dyn_rake_deg-CAL.AERO.REF_RAKE)
        pitch_efficiency = max(CAL.AERO.MIN_RAKE_EFF,1.0-(CAL.AERO.RAKE_SENSE*(rake_error**2)))
        if self.is_porpoising(track,V_km_h,Q=Q):
            if getattr(self,"_steady_aero",False):
                stall_factor = CAL.AERO.PORP_STALL_BASE
            else:
                w_n = math.sqrt(self.chassis.spring_coeff/(self.mass/4.0))
                zeta = self.chassis.damping_ratio
                w_d = w_n*math.sqrt(max(0.0,1.0-(zeta**2)))
                decay = math.exp(-zeta*w_n*(self.current_lap_time%CAL.AERO.PORP_CYCLE))
                oscillation = math.cos(w_d*self.current_lap_time)*decay
                stall_factor = CAL.AERO.PORP_STALL_BASE+(CAL.AERO.PORP_STALL_AMP*oscillation)
            return round(base_CL*pitch_efficiency*stall_factor,3)
        else:
            return round(base_CL*pitch_efficiency,3)
    def get_downforce(self,track,V_km_h,acc=None):
        ch = self.chassis
        v = V_km_h/_V_CONV
        Q = 0.5*track.air_density*v*v
        m = self.dry_mass+(self.tank.fuel.fuel_density*self.tank.current_volume)
        r_t = self.tire.diameter*0.5
        eff_m = m+(self.tire.rotational_inertia/(r_t*r_t))
        h = ch.front_wing_health*0.01
        fw_df = ch.front_wing_rating*h
        rw_df = ch.rear_wing_rating*((1.0-_RW_FW_DEP)+(_RW_FW_DEP*h))
        ge_df = ch.ground_effect_rating*((1.0-_FLOOR_FW_DEP)+(_FLOOR_FW_DEP*h))
        ch_df = ge_df+rw_df+fw_df
        base_IGE = ch.ground_effect_rating
        ut = self.undertray_area/self.frontal_area
        base_df = Q*((ut*base_IGE)+ch_df)*self.downforce_setup
        if acc is None:
            bw_cd = (self.frontal_area*_BW_FRONT_CD)+((ch.length/_MAX_LEN)*_BW_REAR_CD)+ch.bodywork
            acc_val = -Q*bw_cd*self.drag_setup/eff_m
        else:
            acc_val = acc
        wt = (m*acc_val*self.CoG_height)/ch.wheelbase
        wing_total = fw_df+rw_df
        wing_bias = ((fw_df/wing_total)-0.5) if wing_total > _MIN_V else 0.0
        fs = (ch.weight_dist_front+(wing_bias*_BAL_WING_SENSE)+((ch.static_rake_deg-_REF_RAKE)*_BAL_RAKE_SENSE))*(h**_BROKEN_FW_EXP)
        if fs < _MIN_FRONT_SHARE:
            fs = _MIN_FRONT_SHARE
        elif fs > _MAX_FRONT_SHARE:
            fs = _MAX_FRONT_SHARE
        sp2 = ch.spring_coeff*2.0
        dyn_f = ch.ride_height_front-((base_df*fs-wt)/sp2)
        dyn_f = max(dyn_f,_SKID_BLOCK)
        dyn_r = ch.ride_height_rear-((base_df*(1.0-fs)+wt)/sp2)
        dyn_r = max(dyn_r,_SKID_BLOCK)
        rake_err = math.degrees(math.atan((dyn_r-dyn_f)/ch.wheelbase))-_REF_RAKE
        pitch_eff = 1.0-(_RAKE_SENSE*rake_err*rake_err)
        pitch_eff = max(pitch_eff,_MIN_RAKE_EFF)
        dive_pen = (-wt/sp2)*0.5 if wt < 0.0 else 0.0
        est_rh = ((dyn_f+dyn_r)*0.5)-((m*_GF)/(sp2*2.0))-dive_pen
        if est_rh <= ch.stall_height:
            if getattr(self,"_steady_aero",False):
                stall_factor = _PORP_STALL_BASE
            else:
                w_n = math.sqrt(ch.spring_coeff/(m*0.25))
                zeta = ch.damping_ratio
                w_d = w_n*math.sqrt(max(0.0,1.0-(zeta*zeta)))
                t_c = self.current_lap_time
                stall_factor = _PORP_STALL_BASE+(_PORP_STALL_AMP*math.cos(w_d*t_c)*math.exp(-zeta*w_n*(t_c%_PORP_CYCLE)))
            IGE = base_IGE*pitch_eff*stall_factor
        else:
            IGE = base_IGE*pitch_eff
        return ((ut*IGE)+ch_df)*self.downforce_setup*self.aero_df_mult*Q
    def get_drag(self,track,V_km_h,df=None):
        v = V_km_h/_V_CONV
        Q = 0.5*track.air_density*v*v
        ch = self.chassis
        base_drag = Q*((self.frontal_area*_BW_FRONT_CD)+((ch.length/_MAX_LEN)*_BW_REAR_CD)+ch.bodywork)*self.drag_setup*self.aero_drag_mult
        return base_drag+(_INDUCED_DRAG*(df if df is not None else self.get_downforce(track,V_km_h)))
    def get_torque(self,RPM):
        eng = self.engine
        if RPM > eng.max_RPM:
            RPM = eng.max_RPM
        elif RPM < eng.idle_RPM:
            RPM = eng.idle_RPM
        pt_rpm = eng.max_RPM*_TQ_PEAK_MULT
        x = RPM/pt_rpm
        tq = eng.torque*(_TQ_BASE_MULT*x-_TQ_QUAD_MULT*x*x)
        if RPM > pt_rpm:
            tq *= (1.0-_TQ_DROP_RATE*(((RPM-pt_rpm)/(eng.max_RPM-pt_rpm))**_TQ_DROP_EXP))
        if tq <= 0.0:
            return 0.0
        return tq*eng.mech_eff*(_ENG_LOSS_BASE**((100.0-eng.health)/_ENG_LOSS_SCALE))
    def get_power(self,RPM):
        return round(self.get_torque(RPM)*RPM*2*math.pi/PHY.FIXED_VELOCITY_TO_RPM_CONVERSION_MULTIPLIER,1)
    def get_HP(self,RPM):
        return round(self.get_power(RPM)*PHY.FIXED_WATT_TO_HP_CONVERSION_MULTIPLIER,1)
    def get_gear_and_RPM(self,V_km_h):
        V = max(V_km_h,PHY.MIN_VELOCITY_SENSE)/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER
        if not hasattr(self,"shift_timer"):
            self.shift_timer = 0.0
        wheel_RPM = (V*PHY.FIXED_VELOCITY_TO_RPM_CONVERSION_MULTIPLIER)/(math.pi*self.tire.diameter)
        engine_RPM = wheel_RPM*self.gear_ratios[self.current_gear-1]*self.transmission.final_drive
        actual_RPM = max(min(engine_RPM,self.engine.max_RPM),self.engine.idle_RPM)
        return self.current_gear,round(actual_RPM,0)
    def get_thrust(self,V_km_h,gear,RPM):
        if getattr(self,"shift_timer",0.0) > 0.0:
            return 0.0
        ratio = self.gear_ratios[gear-1]*self.transmission.final_drive
        eff = (self.get_torque(RPM)*ratio*self.transmission.mech_eff)/((self.tire.diameter*0.5)*(1.0+_DT_INERTIA*ratio*ratio))
        return max(0.0,eff)
    def get_acceleration(self,track,V_km_h,gear,RPM,throttle,brake,use_perceived=False):
        if throttle > 0.0 and brake > 0.0:
            if throttle > brake:
                throttle -= brake
                brake = 0.0
            elif brake > throttle:
                brake -= throttle
                throttle = 0.0
            else:
                throttle = 0.0
                brake = 0.0
        f_b,r_b,_ = self.apply_brakes(V_km_h,brake)
        m = self.dry_mass+(self.tank.fuel.fuel_density*self.tank.current_volume)
        r_t = self.tire.diameter*0.5
        eff_m = m+(self.tire.rotational_inertia/(r_t*r_t))
        v = V_km_h/_V_CONV
        Q = 0.5*track.air_density*v*v
        ch = self.chassis
        base_drag = Q*((self.frontal_area*_BW_FRONT_CD)+((ch.length/_MAX_LEN)*_BW_REAR_CD)+ch.bodywork)*self.drag_setup*self.aero_drag_mult
        raw_t = 0.0
        if brake > 0.0:
            est_acc = -min(((f_b+r_b)/r_t+base_drag)/eff_m,CAL.BRAKE.AVG_BRAKING_G*_GF*brake)
        elif throttle > 0.0:
            raw_t = self.get_thrust(V_km_h,gear,RPM)*throttle
            est_acc = (raw_t-base_drag)/eff_m
        else:
            est_acc = -base_drag/eff_m
        df = self.get_downforce(track,V_km_h,acc=est_acc)
        drag = base_drag+(_INDUCED_DRAG*df)
        roll = self.tire.rolling_res*m*_GF if V_km_h > _MIN_V else 0.0
        if throttle > 0.0:
            _,rear_load,_ = self.get_dynamic_wheel_load(track,V_km_h,gear,RPM,throttle,0.0,acc=0.0,use_perceived=use_perceived,df=df)
            max_trac = rear_load*self.get_effective_friction_coeff(use_perceived=use_perceived)
            act_f = max_trac*(_K_FLOOR+_K_RANGE*(max_trac/(max(1.0,raw_t)))) if raw_t > max_trac else raw_t
            return (act_f-(drag+roll))/eff_m
        if brake > 0.0:
            raw_bf = (f_b+r_b)/r_t
            max_bg = (m*_GF+df)*self.get_effective_friction_coeff(use_perceived=use_perceived)
            return (-(min(max_bg,raw_bf))-(drag+roll))/eff_m
        return -(drag+roll)/eff_m
    def get_braking_distance(self,track,V_i,gear,RPM,V_target,use_perceived=False):
        if V_i <= V_target:
            return 0.0
        real_temp = self.brakes.temp
        acc_initial = self.get_acceleration(track,V_i,gear,RPM,0.0,1.0,use_perceived=use_perceived)
        dT_per_sec = (self.brakes.temp-real_temp)/DT
        self.brakes.temp = real_temp
        v_i_ms = V_i/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER
        v_t_ms = V_target/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER
        v_mid_ms = math.sqrt(((v_i_ms**2)+(v_t_ms**2))/2.0)
        V_mid = v_mid_ms*PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER
        est_dur = (v_i_ms-v_t_ms)/max(abs(acc_initial),PHY.GF*CAL.BRAKE.DIST_ACCEL_G_FLOOR)
        self.brakes.temp = max(CAL.BRAKE.PREHEAT_TEMP,real_temp+(dT_per_sec*est_dur*CAL.BRAKE.DIST_MID_HEAT))
        acc_mid = self.get_acceleration(track,V_mid,gear,RPM,0.0,1.0,use_perceived=use_perceived)
        self.brakes.temp = max(CAL.BRAKE.PREHEAT_TEMP,real_temp+(dT_per_sec*est_dur*CAL.BRAKE.DIST_END_HEAT))
        acc_target = self.get_acceleration(track,V_target,gear,RPM,0.0,1.0,use_perceived=use_perceived)
        self.brakes.temp = real_temp
        a1 = abs(acc_initial) if acc_initial < CAL.BRAKE.DECEL_THRESH else PHY.GF
        a2 = abs(acc_mid) if acc_mid < CAL.BRAKE.DECEL_THRESH else PHY.GF
        a3 = abs(acc_target) if acc_target < CAL.BRAKE.DECEL_THRESH else PHY.GF
        avg_inv_acc = ((1.0/a1)+(4.0/a2)+(1.0/a3))/6.0
        distance = ((v_i_ms**2)-(v_t_ms**2))*0.5*avg_inv_acc
        return round(distance,1)
    def get_dynamic_wheel_load(self,track,V_km_h,gear,RPM,throttle,brake,acc=None,use_perceived=False,df=None):
        if acc is None:
            acc = self.get_acceleration(track,V_km_h,gear,RPM,throttle,brake,use_perceived=use_perceived)
        m = self.dry_mass+(self.tank.fuel.fuel_density*self.tank.current_volume)
        wdf = self.chassis.weight_dist_front
        mg = m*_GF
        wt = (m*acc*self.CoG_height)/self.chassis.wheelbase
        total_df = df if df is not None else self.get_downforce(track,V_km_h)
        df_f = total_df*self.get_front_aero_share()
        return (mg*wdf-wt)+df_f,(mg*(1.0-wdf)+wt)+(total_df-df_f),wt
    def get_front_aero_share(self,rake_deg=None):
        ch = self.chassis
        h = ch.front_wing_health*0.01
        fw_df = ch.front_wing_rating*h
        rw_df = ch.rear_wing_rating*((1.0-_RW_FW_DEP)+(_RW_FW_DEP*h))
        wing_total = fw_df+rw_df
        wing_bias = ((fw_df/wing_total)-0.5) if wing_total > _MIN_V else 0.0
        active_rake = ch.static_rake_deg if rake_deg is None else rake_deg
        ds = (ch.weight_dist_front+(wing_bias*_BAL_WING_SENSE)+((active_rake-_REF_RAKE)*_BAL_RAKE_SENSE))*(h**_BROKEN_FW_EXP)
        if ds < _MIN_FRONT_SHARE:
            return _MIN_FRONT_SHARE
        if ds > _MAX_FRONT_SHARE:
            return _MAX_FRONT_SHARE
        return ds
    def get_grip(self,track,V_km_h,gear,RPM,throttle,brake,corner_radius,use_perceived=False):
        velocity = V_km_h/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER
        front_load,rear_load,_ = self.get_dynamic_wheel_load(track,V_km_h,gear,RPM,throttle,brake,use_perceived=use_perceived)
        static_front_mass = self.mass*self.chassis.weight_dist_front
        static_rear_mass = self.mass*(1.0-self.chassis.weight_dist_front)
        lateral_acc_ms2 = ((velocity**2)/corner_radius) if corner_radius > CAL.SIM.MIN_CORNER_RADIUS else 0.0
        lateral_g = lateral_acc_ms2/PHY.GF
        thrust_N = self.get_thrust(V_km_h,gear,RPM)*throttle
        acc_g_rear = thrust_N/(static_rear_mass*PHY.GF)
        brake_mu = self.apply_friction_coeff()
        clamping_F_N = self.brakes.pressure*brake*self.brakes.area
        total_brake_force_N = (clamping_F_N*self.brakes.radius*brake_mu*2.0)/(self.tire.diameter/2.0)
        front_brake_force_N = total_brake_force_N*self.brakes.front_bias
        rear_brake_force_N = total_brake_force_N*(1.0-self.brakes.front_bias)
        brake_g_front = front_brake_force_N/(static_front_mass*PHY.GF)
        brake_g_rear = rear_brake_force_N/(static_rear_mass*PHY.GF)
        front_stress_g = math.sqrt((lateral_g**2)+(brake_g_front**2))
        long_rear_stress_g = max(acc_g_rear,brake_g_rear)
        rear_stress_g = math.sqrt((lateral_g**2)+(long_rear_stress_g**2))
        mu_eff = self.get_effective_friction_coeff(use_perceived=use_perceived)
        front_lat_g = lateral_g*(static_front_mass/(static_front_mass+static_rear_mass))*2.0
        rear_lat_g = lateral_g*(static_rear_mass/(static_front_mass+static_rear_mass))*2.0
        total_lat_transfer_N = (self.mass*lateral_acc_ms2*self.CoG_height)/self.chassis.track_width
        front_lat_transfer = total_lat_transfer_N*self.chassis.weight_dist_front
        rear_lat_transfer = total_lat_transfer_N*(1.0-self.chassis.weight_dist_front)
        front_outer_load = (front_load/2.0)+front_lat_transfer
        front_inner_load = max((front_load/2.0)-front_lat_transfer,0.0)
        rear_outer_load = (rear_load/2.0)+rear_lat_transfer
        rear_inner_load = max((rear_load/2.0)-rear_lat_transfer,0.0)
        mu_f_outer,_ = self.get_pacejka_lateral_mu(front_lat_g,front_outer_load,mu_eff)
        mu_f_inner,_ = self.get_pacejka_lateral_mu(front_lat_g,front_inner_load,mu_eff)
        mu_r_outer,_ = self.get_pacejka_lateral_mu(rear_lat_g,rear_outer_load,mu_eff)
        mu_r_inner,_ = self.get_pacejka_lateral_mu(rear_lat_g,rear_inner_load,mu_eff)
        front_grip_force_N = (front_outer_load*mu_f_outer+front_inner_load*mu_f_inner)*self.tire.load_eff
        rear_grip_force_N = (rear_outer_load*mu_r_outer+rear_inner_load*mu_r_inner)*self.tire.load_eff
        current_front_limit_g = front_grip_force_N/(static_front_mass*PHY.GF)
        current_rear_limit_g = rear_grip_force_N/(static_rear_mass*PHY.GF)
        long_g_f = abs(brake_g_front)
        long_g_r = max(abs(acc_g_rear),abs(brake_g_rear))
        kamm_f = math.sqrt(max(CAL.SIM.KAMM_FLOOR,1.0-(long_g_f/max(CAL.SIM.MIN_GRIP_G_SENSE,current_front_limit_g))**2.0))
        kamm_r = math.sqrt(max(CAL.SIM.KAMM_FLOOR,1.0-(long_g_r/max(CAL.SIM.MIN_GRIP_G_SENSE,current_rear_limit_g))**2.0))
        current_front_limit_g = round(current_front_limit_g*kamm_f,4)
        current_rear_limit_g = round(current_rear_limit_g*kamm_r,4)
        front_grip_usage = round(front_stress_g/max(CAL.SIM.MIN_GRIP_G_SENSE,current_front_limit_g),3)
        rear_grip_usage = round(rear_stress_g/max(CAL.SIM.MIN_GRIP_G_SENSE,current_rear_limit_g),3)
        return front_grip_usage,rear_grip_usage
    def get_effective_friction_coeff(self,use_perceived=False):
        if use_perceived and not getattr(self,"calibrating",False) and self.driver.perceived_mu > 0.0:
            return self.driver.perceived_mu
        t = self.tire
        sw = t.wear*_T_WEAR_MULT
        pre_pen = _T_PRE_CLIFF*min(_T_CLIFF_START,sw)
        cliff_pen = ((((sw-_T_CLIFF_START)/(1.0-_T_CLIFF_START))**_T_WEAR_EXP)*_T_WEAR_SCALE) if sw > _T_CLIFF_START else 0.0
        base_mu = t.friction_coeff*(1.0-(pre_pen+cliff_pen))
        heat = t.heat_index
        if _T_OPT_LO <= heat <= _T_OPT_HI:
            sm = 1.0
        else:
            hv = (_T_OPT_LO-heat) if heat < _T_OPT_LO else (heat-_T_OPT_HI)
            sm = 1.0-(_T_THERM_PEN*hv*hv)
            sm = max(sm,_T_THERM_MIN)
        w = self.weather_seq[self.current_lap-1]
        spec = t.spec
        if spec in _DRY_LABELS:
            wgf = 1.0-((w**_T_SLICK_EXP)*_T_SLICK_SCALE) if w > 0.0 else 1.0
            wgf = max(wgf,_T_SLICK_MIN)
        elif spec == "Intermediate":
            wgf = _T_INTER_DRY if w < _DRY_THRESH else max(_T_INTER_MIN,1.0-abs(w-_W_MEAN_WET))
        elif spec == "Wet":
            wgf = _T_WET_DRY if w < _WET_HALF else max(_T_WET_MIN,1.0-abs(w-_W_MEAN_EXT)*_T_WET_VAR)
        else:
            wgf = 1.0
        return base_mu*sm*wgf*(1.0+(self.driver.val_wet*w))
    def get_throttle_limit(self,track,V_km_h,gear,RPM,use_perceived=False):
        rear_aero_share = 1.0-self.get_front_aero_share()
        rear_load = (self.mass*PHY.GF*(1.0-self.chassis.weight_dist_front))+(self.get_downforce(track,V_km_h)*rear_aero_share)
        traction_limit = rear_load*self.get_effective_friction_coeff(use_perceived=use_perceived)
        base_limit = min(1.0,(traction_limit/max(1.0,self.get_thrust(V_km_h,gear,RPM)))*(1.0+(self.driver.val_traction_smoothness/CAL.DRIVER.TRACTION_DIV)))
        if use_perceived and not getattr(self,"calibrating",False):
            base_limit *= (1.0-(self.get_tire_weather_mismatch()*CAL.MISMATCH.THROTTLE_CAUTION))
        return round(max(0.0,base_limit),4)
    def get_pacejka_lateral_mu(self,lateral_g,F_z_load,mu_eff):
        scaled_g = abs(lateral_g)*(CAL.TIRE.PACEJKA_REF_MU/max(CAL.TIRE.PACEJKA_MU_MIN,mu_eff))
        alpha_deg = scaled_g/CAL.TIRE.PACEJKA_SLIP_DIV
        alpha_rad = math.radians(alpha_deg)
        C = CAL.TIRE.PACEJKA_C
        B = CAL.TIRE.PACEJKA_B
        E = CAL.TIRE.PACEJKA_E
        F_z0 = CAL.TIRE.PACEJKA_FZ0
        df_z = CAL.TIRE.PACEJKA_DFZ
        load_shift = (F_z_load-F_z0)/F_z0
        load_sensitivity = max(CAL.TIRE.PACEJKA_LOAD_MIN,1.0+(df_z*load_shift))
        D = mu_eff*load_sensitivity
        phi = B*alpha_rad
        mu_lateral = D*math.sin(C*math.atan(phi-E*(phi-math.atan(phi))))
        if lateral_g < CAL.TIRE.PACEJKA_LAT_G_MIN:
            return mu_eff,0.0
        return round(abs(mu_lateral),4),round(alpha_deg,2)
    def get_max_cornering_speed(self,track,corner_radius,use_perceived=False):
        low_v = CAL.SIM.CORNER_SEARCH_MIN
        high_v = CAL.SIM.MAX_STR_SPEED
        max_v = CAL.SIM.CORNER_SEARCH_MIN
        last_f_u = 1.0
        last_r_u = 1.0
        real_temp = self.brakes.temp
        self._steady_aero = True
        for _ in range(CAL.SIM.CORNER_SEARCH_ITERS):
            mid_v = (low_v+high_v)/2.0
            gear,RPM = self.estimate_gear_and_RPM(mid_v)
            front_usage,rear_usage = self.get_grip(track,mid_v,gear,RPM,0.0,0.0,corner_radius,use_perceived=use_perceived)
            self.brakes.temp = real_temp
            if max(front_usage,rear_usage) > 1.0:
                high_v = mid_v
            else:
                max_v = mid_v
                low_v = mid_v
                last_f_u = front_usage
                last_r_u = rear_usage
        self._steady_aero = False
        corner_balance = round(max(-1.0,min(1.0,last_r_u-last_f_u)),4)
        if not getattr(self,"calibrating",False):
            self.handling_balance = corner_balance
        if use_perceived and not getattr(self,"calibrating",False):
            caution_mult = 1.0-(self.get_tire_weather_mismatch()*CAL.MISMATCH.CORNER_CAUTION)
            max_v *= self.driver.get_effective_pace_multiplier(corner_balance)*caution_mult*CAL.MODE.PACE[self.chassis_mode]
        return round(max_v,1)
    def get_live_wear_rates(self,track):
        samples = getattr(self,"compound_wear_samples",{"Soft":[],"Hard":[],"Intermediate":[],"Wet":[]})
        abras_mult = max(CAL.TIRE.SURFACE_FLOOR,1.0+(track.abrasiveness*CAL.TIRE.SURFACE_SCALE))
        fallback_soft = max(CAL.STRATEGY.FALLBACK_SOFT_RANGE[0],min(CAL.STRATEGY.FALLBACK_SOFT_RANGE[1],CAL.STRATEGY.FALLBACK_SOFT_PER_KM*track.calculated_length*abras_mult))
        ratio_h_to_s = (C2.wear_rate/C1.wear_rate)*CAL.STRATEGY.HARD_WEAR_CORR
        w_win = CAL.STRATEGY.WEAR_SAMPLE_WIN
        if len(samples["Soft"]) > 0:
            soft_wpl = float(np.median(samples["Soft"][-w_win:]))
        elif len(samples["Hard"]) > 0:
            soft_wpl = float(np.median(samples["Hard"][-w_win:]))/ratio_h_to_s
        else:
            soft_wpl = fallback_soft
        if len(samples["Hard"]) > 0:
            hard_wpl = float(np.median(samples["Hard"][-w_win:]))
        else:
            hard_wpl = soft_wpl*ratio_h_to_s
        if len(samples["Intermediate"]) > 0:
            inter_wpl = float(np.median(samples["Intermediate"][-w_win:]))
        else:
            inter_wpl = soft_wpl*(C3.wear_rate/C1.wear_rate)
        if len(samples["Wet"]) > 0:
            wet_wpl = float(np.median(samples["Wet"][-w_win:]))
        else:
            wet_wpl = soft_wpl*(C4.wear_rate/C1.wear_rate)
        return {"Soft":max(CAL.STRATEGY.MIN_WPL_FLOORS[0],soft_wpl),"Hard":max(CAL.STRATEGY.MIN_WPL_FLOORS[1],hard_wpl),"Intermediate":max(CAL.STRATEGY.MIN_WPL_FLOORS[2],inter_wpl),"Wet":max(CAL.STRATEGY.MIN_WPL_FLOORS[3],wet_wpl)}
    def get_pit_loss_time(self,track):
        discipline = self.crew.sporting_director_pit_crew_discipline
        base_stop = CAL.PIT.STOP_TIME_AVG+(((REG.PERSONNEL.CREW_RATING_RANGE[1]+1)-discipline)/(REG.PERSONNEL.CREW_RATING_RANGE[1]+1))*(CAL.PIT.STOP_TIME_AVG/CAL.PIT.DISCIPLINE_DIV)
        start_len = track.map[0][1] if track.map[0][0] == "Straight" else CAL.PIT.FALLBACK_LANE_LEN
        pit_lane_time = start_len/(REG.SPORT.PIT_LANE_SPEED/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER)
        race_start_time = start_len/(CAL.STRATEGY.PIT_REF_SPEED/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER)
        return round(base_stop+max(0.0,pit_lane_time-race_start_time)+CAL.STRATEGY.OUTLAP_LOSS,2)
    def estimate_RK2(self,track,gear,RPM,throttle,brake):
        dt = DT
        v0 = self.speed/_V_CONV
        x0 = self.current_lap_dist
        bt0 = self.brakes.temp
        a1 = self.get_acceleration(track,self.speed,gear,RPM,throttle,brake)
        bt1 = self.brakes.temp
        self.brakes.temp = bt0
        vm = max(0.0,v0+0.5*a1*dt)
        a2 = self.get_acceleration(track,vm*_V_CONV,gear,RPM,throttle,brake)
        self.brakes.temp = bt1
        vf = max(0.0,v0+a2*dt)
        self.speed = vf*_V_CONV
        self.current_lap_dist = x0+0.5*(v0+vf)*dt
        self.current_lap_time += dt
        return (vf-v0)/dt
    def update_gearbox(self,V_km_h):
        V = max(V_km_h,PHY.MIN_VELOCITY_SENSE)/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER
        if not hasattr(self,"shift_timer"):
            self.shift_timer = 0.0
        if self.shift_timer > 0:
            self.shift_timer -= DT
            return
        wheel_RPM = (V*PHY.FIXED_VELOCITY_TO_RPM_CONVERSION_MULTIPLIER)/(math.pi*self.tire.diameter)
        engine_RPM = wheel_RPM*self.gear_ratios[self.current_gear-1]*self.transmission.final_drive
        shift_penalty = CAL.POWERTRAIN.SHIFT_PENALTY_BASE**((100.0-self.transmission.health)/CAL.POWERTRAIN.CLUTCH_QUALITY)
        driver_shift_RPM = min(self.shift_RPM*self.driver.val_shifting*CAL.MODE.SHIFT_RPM[self.engine_mode],self.engine.max_RPM)
        if self.current_gear > 1:
            current_ratio = self.gear_ratios[self.current_gear-1]
            lower_ratio = self.gear_ratios[self.current_gear-2]
            downshift_RPM = driver_shift_RPM*(current_ratio/lower_ratio)*CAL.POWERTRAIN.TARGET_RPM_MULT
            downshift_RPM = max(downshift_RPM,self.engine.idle_RPM)
        else:
            downshift_RPM = self.engine.idle_RPM
        is_cal = getattr(self,"calibrating",False)
        shifted = None
        if engine_RPM >= driver_shift_RPM and self.current_gear < self.transmission.gear_count:
            self.current_gear += 1
            self.shift_timer = CAL.POWERTRAIN.UPSHIFT_DUR*shift_penalty
            shifted = "Upshift"
        elif engine_RPM < downshift_RPM and self.current_gear > 1:
            self.current_gear -= 1
            self.shift_timer = CAL.POWERTRAIN.DOWNSHIFT_DUR*shift_penalty
            shifted = "Downshift"
        if shifted is not None and not is_cal:
            miss_prob = CAL.MISTAKE.SHIFT_BASE_PROB*(1.0+((1.0-self.driver.val_consistency)*CAL.MISTAKE.SHIFT_CONS_W)+(self.driver.fatigue*CAL.MISTAKE.SHIFT_FAT_W))*CAL.MODE.RISK[self.chassis_mode]
            if random.random() < miss_prob:
                extra_delay = round(random.uniform(CAL.MISTAKE.SHIFT_DELAY_RANGE[0],CAL.MISTAKE.SHIFT_DELAY_RANGE[1]),2)
                self.shift_timer += extra_delay
                self.transmission.health = max(0.0,self.transmission.health-CAL.MISTAKE.SHIFT_TRANS_DMG)
                if shifted == "Downshift":
                    self.engine.health = max(0.0,self.engine.health-CAL.MISTAKE.SHIFT_ENG_DMG)
                self.driver.lap_mistakes += 1
                self.driver.incidents["gear"] += 1
                self.driver.update_confidence(-CAL.DRIVER.CONF_SHIFT_DROP)
    def estimate_gear_and_RPM(self,V_km_h):
        V = max(V_km_h,PHY.MIN_VELOCITY_SENSE)/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER
        wheel_RPM = (V*PHY.FIXED_VELOCITY_TO_RPM_CONVERSION_MULTIPLIER)/(math.pi*self.tire.diameter)
        estimated_gear = 1
        driver_shift_RPM = min(self.shift_RPM*self.driver.val_shifting*CAL.MODE.SHIFT_RPM[self.engine_mode],self.engine.max_RPM)
        for i in range(self.transmission.gear_count):
            rpm = wheel_RPM*self.gear_ratios[i]*self.transmission.final_drive
            if rpm < driver_shift_RPM:
                estimated_gear = i+1
                break
        else:
            estimated_gear = self.transmission.gear_count
        engine_RPM = wheel_RPM*self.gear_ratios[estimated_gear-1]*self.transmission.final_drive
        actual_RPM = max(min(engine_RPM,self.engine.max_RPM),self.engine.idle_RPM)
        return estimated_gear,round(actual_RPM,0)
    def consume_fuel(self,RPM,throttle):
        consumed = round((self.get_power(RPM)*throttle)/(self.tank.fuel.energy_density*self.engine.thermal_eff)*DT,6)
        self.tank.current_volume -= consumed/self.tank.fuel.fuel_density
        if self.tank.current_volume <= 0.0:
            self.tank.current_volume = 0.0
            if not getattr(self,"calibrating",False):
                self.status = f"❌ Lap {int(self.current_lap):02d} | {self.driver.name!s} {self.driver.number!s} ({self.constructor!s}) | DNF: Out Of Fuel (Empty Tank)"
        return consumed
    def wear_tires(self,track,V_km_h,gear,RPM,throttle,brake,is_corner=False,acc=None,extra_wear=0.0,extra_heat=0.0,is_offtrack=False):
        front_load,rear_load,_ = self.get_dynamic_wheel_load(track,V_km_h,gear,RPM,throttle,brake,acc=acc)
        load_factor = ((front_load+rear_load)/(self.mass*PHY.GF))**CAL.TIRE.LOAD_EXP
        slip_factor = CAL.TIRE.SLIP_BASE+(throttle**2)*CAL.TIRE.SLIP_THROTTLE+(brake**2)*CAL.TIRE.SLIP_BRAKE
        speed_factor = PHY.MIN_VELOCITY_SENSE+(V_km_h/CAL.SIM.MAX_STR_SPEED)
        heat_factor = CAL.TIRE.BRAKE_HEAT_BASE+max(0.0,(self.brakes.temp-REG.BRAKE.STEEL_MILESTONES[2])/REG.BRAKE.STEEL_MILESTONES[3])
        current_wetness = self.weather_seq[self.current_lap-1]
        wet_wear_factor = 1.0
        if self.tire.spec in REG.TIRE.DRY_LABELS:
            wet_wear_factor = max(CAL.TIRE.SLICK_WET_WEAR_MIN,1.0-current_wetness)
        elif self.tire.spec == "Intermediate" and current_wetness < ((CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/CAL.WEATHER.DRY_THRESH_DIV):
            wet_wear_factor = CAL.TIRE.INTER_DRY_WEAR
        elif self.tire.spec == "Wet" and current_wetness < ((CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/2):
            wet_wear_factor = CAL.TIRE.WET_DRY_WEAR
        surface_multiplier = max(CAL.TIRE.SURFACE_FLOOR,1.0+(track.abrasiveness*CAL.TIRE.SURFACE_SCALE))
        dirty_wear = 1.0+(self.dirty_air_factor*CAL.RACE.DIRTY_AIR_WEAR_PENALTY)
        dirty_heat = 1.0+(self.dirty_air_factor*CAL.RACE.DIRTY_AIR_HEAT_BONUS)
        self.tire.wear += load_factor*slip_factor*speed_factor*heat_factor*self.tire.wear_rate*wet_wear_factor*surface_multiplier*self.driver.val_smoothness*CAL.MODE.TIRE_WEAR[self.chassis_mode]*dirty_wear*DT
        if extra_wear > 0.0:
            self.tire.wear += extra_wear/CAL.TIRE.WEAR_MULT
        self.tire.wear = min(1.0/CAL.TIRE.WEAR_MULT,self.tire.wear)
        dynamic_heat = speed_factor*max(1.0,slip_factor)*CAL.TIRE.DYN_HEAT_MULT*dirty_heat
        if is_offtrack:
            self.tire.heat_index -= (CAL.TIRE.AMBIENT_COOLING*CAL.TIRE.OFFTRACK_COOL_MULT)*DT
        elif brake > CAL.TIRE.BRAKE_HEAT_THRESH:
            self.tire.heat_index += (CAL.TIRE.BRAKE_HEAT_GEN+(track.heat_index*CAL.WEATHER.TRACK_HEAT_MULT))*self.tire.heat_rate*dynamic_heat*CAL.MODE.TIRE_HEAT[self.chassis_mode]*DT
        elif is_corner:
            self.tire.heat_index += (CAL.TIRE.CORNER_HEAT_GEN+(track.heat_index*CAL.WEATHER.TRACK_HEAT_MULT))*self.tire.heat_rate*dynamic_heat*CAL.MODE.TIRE_HEAT[self.chassis_mode]*DT
        else:
            wind_chill = max(CAL.WEATHER.WIND_COOLING,V_km_h/CAL.SIM.MIN_STR_SPEED)
            water_chill = CAL.WEATHER.WIND_COOLING+(current_wetness*CAL.WEATHER.WATER_COOLING)
            ambient_temp = CAL.WEATHER.BASE_AMBIENT_TEMP+(track.heat_index*CAL.WEATHER.TRACK_TEMP_SCALE)
            if self.tire.heat_index > ambient_temp:
                if self.tire.heat_index > CAL.TIRE.COOL_TARGET:
                    cooling_rate = (self.tire.heat_index-CAL.TIRE.COOL_TARGET)*wind_chill*water_chill
                    self.tire.heat_index -= (cooling_rate*CAL.TIRE.HIGH_TEMP_COOL)*DT
                else:
                    self.tire.heat_index -= (CAL.TIRE.AMBIENT_COOLING*CAL.TIRE.LOW_TEMP_COOL)*water_chill*DT
        if extra_heat != 0.0:
            self.tire.heat_index += extra_heat
        water_drain = current_wetness*CAL.TIRE.WET_DRAINAGE
        if self.tire.spec in REG.TIRE.DRY_LABELS:
            water_drain *= CAL.TIRE.SLICK_DRAINAGE_MULT
        self.tire.heat_index -= water_drain*DT
        self.tire.heat_index = max(CAL.TIRE.PREHEAT,min(self.tire.heat_index,CAL.TIRE.MAX_HEAT))
        if self.tire.heat_index < CAL.TIRE.OPT_WINDOW[0]:
            self.tire.temp_state = "Cold"
        elif self.tire.heat_index <= CAL.TIRE.OPT_WINDOW[1]:
            self.tire.temp_state = "Optimal"
        elif self.tire.heat_index < CAL.TIRE.MAX_WORK_BOUND:
            self.tire.temp_state = "Hot"
        else:
            self.tire.temp_state = "Very Hot"
        return self.tire.wear*CAL.TIRE.WEAR_MULT
    def wear_mechanics(self,track,V_km_h,gear,RPM,throttle,brake):
        dt = DT
        rpm_stress = (RPM/self.engine.max_RPM)**CAL.WEAR.RPM_STRESS_EXP
        thermal_load = (100.0/(self.engine.thermal_eff*100.0))
        engine_drop = rpm_stress*throttle*self.engine.deg_rate*thermal_load*dt*CAL.WEAR.ENGINE_MULT*CAL.MODE.ENGINE_WEAR[self.engine_mode]
        self.engine.health = max(0.0,self.engine.health-engine_drop)
        if hasattr(self,"shift_timer") and self.shift_timer > 0:
            torque_impact = (self.get_torque(RPM)/max(1.0,self.engine.torque))
            trans_drop = torque_impact*self.transmission.deg_rate*dt*CAL.WEAR.TRANS_MULT
            self.transmission.health = max(0.0,self.transmission.health-trans_drop)
        if brake > CAL.WEAR.BRAKE_THRESH:
            kinetic_load = (V_km_h/CAL.SIM.MAX_STR_SPEED)**CAL.WEAR.BRAKE_KINETIC_EXP
            thermal_penalty = 1.0+(max(0.0,(self.brakes.temp-REG.BRAKE.STEEL_MILESTONES[2])/REG.BRAKE.STEEL_MILESTONES[0])**CAL.WEAR.BRAKE_THERMAL_EXP)
            brake_drop = brake*kinetic_load*self.brakes.deg_rate*thermal_penalty*dt*CAL.WEAR.BRAKE_MULT
            self.brakes.health = max(0.0,self.brakes.health-brake_drop)
        chassis_prob = ((CAL.WEAR.DNF_BASE_PROB+CAL.WEAR.DNF_WEAR_MULT*((100.0-self.chassis.reliability)/CAL.WEAR.CHASSIS_DNF_SCALE)**CAL.WEAR.COMP_DNF_EXP)*(dt/CAL.SIM.LAP_TIME_REF))/CAL.WEAR.DNF_PROB_DIV
        engine_prob = ((CAL.WEAR.DNF_BASE_PROB+CAL.WEAR.DNF_WEAR_MULT*((100.0-self.engine.health)/CAL.WEAR.COMP_DNF_SCALE)**CAL.WEAR.COMP_DNF_EXP)*(dt/CAL.SIM.LAP_TIME_REF))/CAL.WEAR.DNF_PROB_DIV*CAL.MODE.ENGINE_WEAR[self.engine_mode]
        trans_prob = ((CAL.WEAR.DNF_BASE_PROB+CAL.WEAR.DNF_WEAR_MULT*((100.0-self.transmission.health)/CAL.WEAR.COMP_DNF_SCALE)**CAL.WEAR.COMP_DNF_EXP)*(dt/CAL.SIM.LAP_TIME_REF))/CAL.WEAR.DNF_PROB_DIV
        brake_prob = ((CAL.WEAR.DNF_BASE_PROB+CAL.WEAR.DNF_WEAR_MULT*((100.0-self.brakes.health)/CAL.WEAR.COMP_DNF_SCALE)**CAL.WEAR.COMP_DNF_EXP)*(dt/CAL.SIM.LAP_TIME_REF))/CAL.WEAR.DNF_PROB_DIV
        tire_left = 100.0*(1.0-(self.tire.wear*CAL.TIRE.WEAR_MULT))
        tire_prob = 0.0
        if tire_left <= 0.0:
            tire_prob = 1.0
        elif tire_left <= CAL.WEAR.PUNCTURE_THRESH:
            tire_prob = (((CAL.WEAR.PUNCTURE_THRESH-tire_left)/CAL.WEAR.PUNCTURE_THRESH)**CAL.WEAR.PUNCTURE_EXP)*dt*CAL.WEAR.PUNCTURE_MULT
        if random.random() < engine_prob or self.engine.health <= 0.0:
            self.status = f"❌ Lap {int(self.current_lap):02d} | {self.driver.name!s} {self.driver.number!s} ({self.constructor!s}) | DNF: {random.choice(DNF_list_engine)}"
        elif random.random() < trans_prob or self.transmission.health <= 0.0:
            self.status = f"❌ Lap {int(self.current_lap):02d} | {self.driver.name!s} {self.driver.number!s} ({self.constructor!s}) | DNF: {random.choice(DNF_list_transmission)}"
        elif random.random() < brake_prob or self.brakes.health <= 0.0:
            self.status = f"❌ Lap {int(self.current_lap):02d} | {self.driver.name!s} {self.driver.number!s} ({self.constructor!s}) | DNF: {random.choice(DNF_list_brakes)}"
        elif random.random() < chassis_prob:
            self.status = f"❌ Lap {int(self.current_lap):02d} | {self.driver.name!s} {self.driver.number!s} ({self.constructor!s}) | DNF: {random.choice(DNF_list_car)}"
        elif random.random() < tire_prob:
            self.status = f"❌ Lap {int(self.current_lap):02d} | {self.driver.name!s} {self.driver.number!s} ({self.constructor!s}) | DNF: Tire Blowout (Puncture)"
        return self.engine.health,self.transmission.health,self.brakes.health
    def estimate_stint_time(self,n_laps,spec,start_wear,wpl,base_lap_s):
        if n_laps <= 0:
            return 0.0
        ref_grip = C1.friction_coeff*C1.load_eff
        base_grip = (C1.friction_coeff*C1.load_eff) if spec == "Soft" else (C2.friction_coeff*C2.load_eff)
        total = 0.0
        cliff_s = CAL.TIRE.WEAR_CLIFF_START
        for k in range(n_laps):
            w = min(1.0,start_wear+((k+0.5)*wpl))
            pre_pen = CAL.TIRE.WEAR_PRE_CLIFF_SLOPE*min(w,cliff_s)
            cliff_pen = ((((w-cliff_s)/(1.0-cliff_s))**CAL.TIRE.WEAR_PEN_EXP)*CAL.TIRE.WEAR_PEN_SCALE) if w > cliff_s else 0.0
            eff_grip = base_grip*(1.0-(pre_pen+cliff_pen))
            deficit = (ref_grip-eff_grip)/ref_grip
            total += base_lap_s*(1.0+(CAL.STRATEGY.GRIP_TIME_SENSE*deficit))
        return total
    def evaluate_pit_strategy(self,track,mode,laps):
        if mode == "Qualifying":
            return False,None
        current_wetness = self.weather_seq[self.current_lap-1]
        if current_wetness >= CAL.STRATEGY.WET_WAIVER_THRESH:
            self.wet_session_triggered = True
        dry_thresh = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/CAL.WEATHER.DRY_THRESH_DIV
        wet_thresh = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_EXTREME_WET)/2.0
        if current_wetness < dry_thresh:
            optimal_cat = "Dry"
        elif current_wetness < wet_thresh:
            optimal_cat = "Intermediate"
        else:
            optimal_cat = "Wet"
        current_cat = "Dry" if self.tire.spec in REG.TIRE.DRY_LABELS else self.tire.spec
        lookahead_laps = getattr(self,"strategy_lookahead",CAL.STRATEGY.WEATHER_LOOKAHEAD)
        rem_laps = (laps-self.current_lap)+1
        wpl_map = self.get_live_wear_rates(track)
        base_lap_s = float(np.median(self.clean_lap_times[-CAL.STRATEGY.LAP_SAMPLE_WIN:])) if len(self.clean_lap_times) > 0 else CAL.SIM.LAP_TIME_REF
        pit_loss_s = self.get_pit_loss_time(track)
        min_stint = max(CAL.STRATEGY.MIN_STINT_LAPS,round(laps*CAL.STRATEGY.MIN_STINT_FRAC))
        has_hard_alloc = (self.tire_alloc is None) or (self.tire_alloc.get("Hard",0) > 0)
        has_dry_alloc = (self.tire_alloc is None) or (self.tire_alloc.get("Soft",0) > 0) or (self.tire_alloc.get("Hard",0) > 0)
        has_wet_alloc = (self.tire_alloc is None) or (self.tire_alloc.get("Intermediate",0) > 0) or (self.tire_alloc.get("Wet",0) > 0)
        must_use_other_dry = (not self.wet_session_triggered) and (len(self.used_dry_compounds) < 2)
        must_use_hard = must_use_other_dry and ("Hard" not in self.used_dry_compounds) and has_hard_alloc
        wear_bias = getattr(self,"strategy_wear_bias",0.0)
        finish_max_w = min(CAL.STRATEGY.FINISH_WEAR_BOUNDS[1],max(CAL.STRATEGY.FINISH_WEAR_BOUNDS[0],CAL.STRATEGY.FINISH_MAX_WEAR+wear_bias))
        plan_max_w = min(finish_max_w-CAL.STRATEGY.PLAN_WEAR_BUFFER,max(CAL.STRATEGY.MIN_PLAN_MAX_WEAR,CAL.STRATEGY.MAX_SAFE_WEAR+(wear_bias*CAL.STRATEGY.PLAN_BIAS_SCALE)))
        hesit_prob = getattr(self,"strategy_hesitation_prob",0.0)
        early_prob = getattr(self,"strategy_early_prob",0.0)
        max_delay = getattr(self,"strategy_max_delay_laps",1)
        early_win = CAL.STRATEGY.EARLY_WINDOW
        broken_wing = self.chassis.front_wing_health <= CAL.PIT.FW_PIT_THRESH
        if broken_wing:
            self.strategy_delay_laps = 0
            if optimal_cat != "Dry":
                return True,optimal_cat
            _,next_spec,_ = self.plan_best_fresh_dry_stint(rem_laps,must_use_hard,wpl_map["Soft"],wpl_map["Hard"],base_lap_s,pit_loss_s,min_stint,max_w=plan_max_w)
            return True,next_spec
        if must_use_hard and rem_laps <= 9:
            return True,"Hard"
        if self.strategy_delay_laps > 0:
            self.strategy_delay_laps -= 1
            return False,None
        wrong_weather = (optimal_cat != current_cat) and (self.current_lap >= self.strategy_gamble_lock_until)
        if wrong_weather:
            lethal_condition = (
                (current_cat == "Dry" and current_wetness > (CAL.WEATHER.MEAN_WET*CAL.STRATEGY.LETHAL_DRY_MULT)) or
                (current_cat == "Intermediate" and (current_wetness > (CAL.WEATHER.MEAN_EXTREME_WET*CAL.STRATEGY.LETHAL_INTER_MAX) or current_wetness < (CAL.WEATHER.MEAN_WET*CAL.STRATEGY.LETHAL_INTER_MIN))) or
                (current_cat == "Wet" and current_wetness < (CAL.WEATHER.MEAN_WET*CAL.STRATEGY.LETHAL_WET_MIN))
            )
            if not lethal_condition and lookahead_laps > 0:
                lookahead_limit = min(self.current_lap+lookahead_laps,len(self.weather_seq))
                for future_idx in range(self.current_lap,lookahead_limit):
                    fw = self.weather_seq[future_idx]
                    f_opt = "Dry" if fw < dry_thresh else ("Intermediate" if fw < wet_thresh else "Wet")
                    if f_opt == current_cat:
                        wrong_weather = False
                        break
        if wrong_weather:
            if rem_laps > 1 and not self.strategy_delay_locked and random.random() < hesit_prob:
                delay_x = min(rem_laps-1,random.randint(CAL.STRATEGY.DELAY_LAPS_RANGE[0],max_delay))
                self.strategy_delay_laps = delay_x-1
                self.strategy_delay_locked = True
                lbl = "lap" if delay_x == 1 else "laps"
                print(f"📡 Lap {int(self.current_lap):02d} | {self.driver.name} {self.driver.number} ({self.constructor}) | Pitwall: Stay out {delay_x} more {lbl}.")
                return False,None
            if optimal_cat != "Dry":
                return True,optimal_cat
            _,next_spec,_ = self.plan_best_fresh_dry_stint(rem_laps,must_use_hard,wpl_map["Soft"],wpl_map["Hard"],base_lap_s,pit_loss_s,min_stint,max_w=plan_max_w)
            return True,next_spec
        if self.current_lap == 1:
            return False,None
        if lookahead_laps > 0 and rem_laps > 1 and early_prob > 0.0 and self.current_lap >= self.strategy_gamble_lock_until:
            w_horizon = min(self.current_lap+min(lookahead_laps,early_win),len(self.weather_seq))
            for future_idx in range(self.current_lap,w_horizon):
                fw = self.weather_seq[future_idx]
                f_opt = "Dry" if fw < dry_thresh else ("Intermediate" if fw < wet_thresh else "Wet")
                if f_opt != current_cat:
                    ahead = (future_idx-self.current_lap)+1
                    if f_opt != "Dry":
                        target = f_opt
                    else:
                        _,target,_ = self.plan_best_fresh_dry_stint(rem_laps,must_use_hard,wpl_map["Soft"],wpl_map["Hard"],base_lap_s,pit_loss_s,min_stint,max_w=plan_max_w)
                    if self.pick_available_compound(target)[0] is not None and random.random() < early_prob:
                        self.strategy_gamble_lock_until = self.current_lap+ahead
                        print(f"📡 Lap {int(self.current_lap):02d} | {self.driver.name} {self.driver.number} ({self.constructor}) | Pitwall: Box early for {target}.")
                        return True,target
                    break
        cur_wear = self.tire.wear*CAL.TIRE.WEAR_MULT
        cur_wpl = wpl_map[self.tire.spec]
        stint_laps_done = self.current_lap-self.stint_start_lap
        pit_decision = False
        chosen_spec = None
        early_k = None
        early_spec = None
        if current_cat != "Dry":
            if (cur_wear+cur_wpl) > finish_max_w:
                pit_decision,chosen_spec = True,self.tire.spec
            elif has_wet_alloc and (cur_wear+(rem_laps*cur_wpl)) > finish_max_w:
                max_fresh_laps = max(1,int(plan_max_w/max(cur_wpl,1e-6)))
                if stint_laps_done >= min_stint and rem_laps <= max_fresh_laps:
                    pit_decision,chosen_spec = True,self.tire.spec
                elif stint_laps_done >= min_stint:
                    laps_to_cliff = int((finish_max_w-cur_wear)/max(cur_wpl,1e-6))
                    if 1 <= laps_to_cliff <= early_win:
                        early_k,early_spec = laps_to_cliff,self.tire.spec
        elif current_cat == "Dry" and (not must_use_hard) and rem_laps <= CAL.STRATEGY.LATE_STINT_HOLD_LAPS and (cur_wear+(rem_laps*cur_wpl)) <= CAL.STRATEGY.LATE_STINT_MAX_WEAR:
            pit_decision = False
        elif (cur_wear+cur_wpl) > finish_max_w:
            _,chosen_spec,_ = self.plan_best_fresh_dry_stint(rem_laps,must_use_hard,wpl_map["Soft"],wpl_map["Hard"],base_lap_s,pit_loss_s,min_stint,max_w=plan_max_w)
            pit_decision = True
        else:
            rain_incoming = False
            if lookahead_laps > 0:
                lookahead_limit = min(self.current_lap+lookahead_laps,len(self.weather_seq))
                for future_idx in range(self.current_lap,lookahead_limit):
                    if self.weather_seq[future_idx] >= dry_thresh:
                        rain_incoming = True
                        break
            if not rain_incoming and has_dry_alloc:
                can_finish_on_cur = (not must_use_hard) and ((cur_wear+(rem_laps*cur_wpl)) <= finish_max_w)
                if stint_laps_done >= min_stint and not (can_finish_on_cur and rem_laps < min_stint):
                    t_fresh,next_spec,stops_if_pit_now = self.plan_best_fresh_dry_stint(rem_laps,must_use_hard,wpl_map["Soft"],wpl_map["Hard"],base_lap_s,pit_loss_s,min_stint,max_w=plan_max_w)
                    t_pit_now = pit_loss_s+t_fresh
                    best_stay = (self.estimate_stint_time(rem_laps,self.tire.spec,cur_wear,cur_wpl,base_lap_s),0) if can_finish_on_cur else (1e18,99)
                    best_stay_k = None
                    max_k = min(rem_laps-1,int((finish_max_w-cur_wear)/max(cur_wpl,1e-6)))
                    for k in range(1,max_k+1):
                        t_f,_,sub_s = self.plan_best_fresh_dry_stint(rem_laps-k,must_use_hard,wpl_map["Soft"],wpl_map["Hard"],base_lap_s,pit_loss_s,min_stint,max_w=plan_max_w)
                        t_k = self.estimate_stint_time(k,self.tire.spec,cur_wear,cur_wpl,base_lap_s)+pit_loss_s+t_f
                        if t_k < best_stay[0]:
                            best_stay = (t_k,1+sub_s)
                            best_stay_k = k
                    margin = CAL.STRATEGY.EXTRA_STOP_MARGIN if (1+stops_if_pit_now) > best_stay[1] else CAL.STRATEGY.SAME_STOP_MARGIN
                    if t_pit_now < (best_stay[0]-margin):
                        pit_decision,chosen_spec = True,next_spec
                    elif best_stay_k is not None and 1 <= best_stay_k <= early_win:
                        early_k,early_spec = best_stay_k,next_spec
        if pit_decision:
            if rem_laps > 1 and not self.strategy_delay_locked and random.random() < hesit_prob:
                delay_x = min(rem_laps-1,random.randint(CAL.STRATEGY.DELAY_LAPS_RANGE[0],max_delay))
                self.strategy_delay_laps = delay_x-1
                self.strategy_delay_locked = True
                lbl = "lap" if delay_x == 1 else "laps"
                print(f"📡 Lap {int(self.current_lap):02d} | {self.driver.name} {self.driver.number} ({self.constructor}) | Pitwall: Stay out {delay_x} more {lbl}.")
                return False,None
            return True,chosen_spec
        if early_k is not None and early_prob > 0.0 and self.pick_available_compound(early_spec)[0] is not None and random.random() < early_prob:
            print(f"📡 Lap {int(self.current_lap):02d} | {self.driver.name} {self.driver.number} ({self.constructor}) | Pitwall: Box early for {early_spec}.")
            return True,early_spec
        self.strategy_delay_locked = False
        return False,None
    def plan_best_fresh_dry_stint(self,rem_laps,must_use_hard,soft_wpl,hard_wpl,base_lap_s,pit_loss_s,min_stint,max_w=None):
        if max_w is None:
            max_w = CAL.STRATEGY.MAX_SAFE_WEAR
        margin = CAL.STRATEGY.EXTRA_STOP_MARGIN
        best_0 = (1e18,None)
        for spec,wpl in (("Soft",soft_wpl),("Hard",hard_wpl)):
            if must_use_hard and spec != "Hard":
                continue
            if (rem_laps*wpl) <= max_w:
                t = self.estimate_stint_time(rem_laps,spec,0.0,wpl,base_lap_s)
                if t < best_0[0]:
                    best_0 = (t,spec)
        best_1 = (1e18,None)
        eff_min = min(min_stint,max(1,rem_laps//2))
        for spec1,wpl1 in (("Soft",soft_wpl),("Hard",hard_wpl)):
            if must_use_hard and spec1 != "Hard":
                continue
            max_l1 = min(rem_laps-1,int(max_w/max(wpl1,1e-6)))
            for spec2,wpl2 in (("Soft",soft_wpl),("Hard",hard_wpl)):
                max_l2 = int(max_w/max(wpl2,1e-6))
                lo = max(eff_min,rem_laps-max_l2)
                hi = min(max_l1,rem_laps-eff_min)
                if lo > hi:
                    lo = max(1,rem_laps-max_l2)
                    hi = min(max_l1,rem_laps-1)
                if lo > hi:
                    continue
                for l1 in range(lo,hi+1):
                    l2 = rem_laps-l1
                    t = self.estimate_stint_time(l1,spec1,0.0,wpl1,base_lap_s)+pit_loss_s+self.estimate_stint_time(l2,spec2,0.0,wpl2,base_lap_s)
                    if t < best_1[0]:
                        best_1 = (t,spec1)
        if best_0[1] is not None and best_0[0] <= (best_1[0]+margin):
            return best_0[0],best_0[1],0
        if best_1[1] is not None:
            return best_1[0],best_1[1],1
        spec1 = "Hard"
        l1 = max(1,min(rem_laps-2,int(max_w/max(hard_wpl,1e-6))))
        sub_t,_,sub_stops = self.plan_best_fresh_dry_stint(rem_laps-l1,False,soft_wpl,hard_wpl,base_lap_s,pit_loss_s,min_stint,max_w=max_w)
        return self.estimate_stint_time(l1,spec1,0.0,hard_wpl,base_lap_s)+pit_loss_s+sub_t,spec1,1+sub_stops
    def parse_segment(self,segment):
        if segment[0] == "Straight":
            return {"Type":"Straight","Length":segment[1],"Name":segment[2]}
        elif segment[0] == "Corner":
            radian = math.radians(segment[1])
            length = segment[2]*radian
            return {"Type":"Corner","Angle":segment[1],"Radius":segment[2],"Length":round(length,1),"Name":segment[3]}
    def format_time(self,raw_time):
        total_ms = round(raw_time*1000)
        minutes = total_ms//60000
        seconds = (total_ms%60000)//1000
        milliseconds = total_ms%1000
        return f"{minutes}:{seconds:02d}.{milliseconds:03d}"
    def record_time(self,raw_time):
        raw_time += random.choice([0,1,2,3,4,5,6,7,8,9])/1000
        return self.format_time(raw_time)
    def save_excel_output(self,track,mode,laps,telemetry_dict,lap_chart_dict,run_tag=None):
        import openpyxl
        os.makedirs("Telemetry",exist_ok=True)
        order_tag,venue_code = get_venue_tag(track)
        surname = self.driver.name.split()[-1]
        ses_code = "FP" if mode == "Free Practice" else ("Q" if mode == "Qualifying" else "R")
        if run_tag and "Run " in run_tag:
            ses_code = f"{ses_code}{run_tag.split('Run ')[1].split('/')[0]}"
        filename = f"{order_tag}. {venue_code}. {ses_code}. {self.driver.number} {surname} ({laps}L). {RUN_STAMP}.xlsx"
        wb = openpyxl.Workbook(write_only=True)
        for sheet_name,data_dict in (("Chart",lap_chart_dict),("Telemetry",telemetry_dict)):
            ws = wb.create_sheet(title=sheet_name)
            ws.append(list(data_dict.keys()))
            cols = [v.tolist() if hasattr(v,"tolist") else list(v) for v in data_dict.values()]
            for row in zip(*cols):
                ws.append(row)
        wb.save(os.path.join("Telemetry",filename))
    def export_telemetry(self,track,mode,laps,run_tag=None):
        if not self.enable_telemetry or self.log_idx == 0:
            return
        idx = self.log_idx
        mat = self.telemetry_matrix[:idx]
        if SAFETY_OUTPUT:
            print(f"📡 {self.driver.name} {self.driver.number} ({self.constructor}) 📡 Pitwall: Max. Speed: {int(mat[:,4].max()):03d} km/h. Max. Downforce: {int(mat[:,10].max()):05d} N. Max. Neck G: {mat[:,21].max():.1f}G. Max. Vertical G: {mat[:,22].max():.1f}G")
        if not TELEMETRY_OUTPUT:
            return
        telemetry = {
            "Lap": [int(val) for val in mat[:,0]],
            "Circuit": [str(track.city)]*idx,
            "Sector": self.log_sector[:idx],
            "Track Wetness (%)": [f"%{round(val*100,1)}" for val in mat[:,1]],
            "Driver": [str(self.driver.name)]*idx,
            "Constructor": [str(self.constructor)]*idx,
            "Engine": [str(self.engine.constructor)]*idx,
            "Lap Distance (m)": mat[:,2],
            "Lap Time (s)": mat[:,3],
            "Velocity (km/h)": [int(val) for val in mat[:,4]],
            "RPM": [int(val) for val in mat[:,5]],
            "Gear": [int(val) for val in mat[:,6]],
            "Acc. (m/s^2)": mat[:,7],
            "Thrust (N)": [int(val) for val in mat[:,8]],
            "Drag (N)": [int(val) for val in mat[:,9]],
            "Downforce (N)": [int(val) for val in mat[:,10]],
            "Front Load (N)": [int(val) for val in mat[:,11]],
            "Rear Load (N)": [int(val) for val in mat[:,12]],
            "Ride Height (m)": mat[:,13],
            "Vehicle Mass (kg.)": mat[:,14],
            "Fuel Spent (kg.)": mat[:,15],
            "Fuel Left (L)": mat[:,16],
            "Tire Left (%)": [f"%{int(100*(1.0-val))}" for val in mat[:,17]],
            "Tire Compound": self.log_tire_compound[:idx],
            "Tire State": self.log_tire_state[:idx],
            "Brake Temp. (°C)": [int(val) for val in mat[:,18]],
            "Brake Pedal (%)": [f"%{int(val*100)}" for val in mat[:,19]],
            "Gas Pedal (%)": [f"%{int(val*100)}" for val in mat[:,20]],
            "Neck G": mat[:,21],
            "Vertical G": mat[:,22],
            "Front Wing Health (%)": [f"%{int(val)}" for val in mat[:,23]],
            "Transmission Health (%)": [f"%{int(val)}" for val in mat[:,24]],
            "Engine Health (%)": [f"%{int(val)}" for val in mat[:,25]],
            "Brake Health (%)": [f"%{int(val)}" for val in mat[:,26]],
            "Driver Fatigue (%)": [f"%{round(val*100,1)}" for val in mat[:,27]],
            "Driver Confidence (%)": [f"%{round(((val-CAL.DRIVER.CONF_MIN)/(CAL.DRIVER.CONF_MAX-CAL.DRIVER.CONF_MIN))*100,1)}" for val in mat[:,28]],
            "Driver Mode": [int(val) for val in mat[:,29]]
        }
        lap_chart = {
            "Lap": [],"Circuit": [],"Track Wetness (%)": [],
            "Driver": [],"Constructor": [],"Engine": [],
            "Lap Time (s)": [],
            "Avg. Velocity (km/h)": [],"Avg. RPM": [],"Avg. Acc. (m/s^2)": [],
            "Avg. Thrust (N)": [],"Avg. Drag (N)": [],"Avg. Downforce (N)": [],
            "Vehicle Mass (kg.)": [],
            "Fuel Left (L)": [],
            "Tire Left (%)": [],"Tire Compound": [],
            "Avg. Brake Pedal (%)": [],"Avg. Gas Pedal (%)": [],
            "Avg. Neck G": [],"Avg. Vertical G": [],
            "Front Wing Health (%)": [],"Transmission Health (%)": [],"Engine Health (%)": [],"Brake Health (%)": [],
            "Driver Fatigue (%)": [],"Driver Confidence (%)": [],"Driver Mode": []
        }
        for lap_num in np.unique(mat[:,0]).astype(int):
            lap_indices = np.where(mat[:,0] == lap_num)[0]
            if len(lap_indices) == 0:
                continue
            lap_mat = mat[lap_indices]
            last_idx = lap_indices[-1]
            lap_chart["Lap"].append(int(lap_num))
            lap_chart["Circuit"].append(str(track.city))
            lap_chart["Track Wetness (%)"].append(f"%{round(lap_mat[:,1].mean()*100,1)}")
            lap_chart["Driver"].append(str(self.driver.name))
            lap_chart["Constructor"].append(str(self.constructor))
            lap_chart["Engine"].append(str(self.engine.constructor))
            lap_chart["Lap Time (s)"].append(self.lap_times_map.get(int(lap_num),self.format_time(lap_mat[:,3][-1])))
            lap_chart["Avg. Velocity (km/h)"].append(int(lap_mat[:,4].mean()))
            lap_chart["Avg. RPM"].append(int(lap_mat[:,5].mean()))
            lap_chart["Avg. Acc. (m/s^2)"].append(round(lap_mat[:,7].mean(),3))
            lap_chart["Avg. Thrust (N)"].append(int(lap_mat[:,8].mean()))
            lap_chart["Avg. Drag (N)"].append(int(lap_mat[:,9].mean()))
            lap_chart["Avg. Downforce (N)"].append(int(lap_mat[:,10].mean()))
            lap_chart["Vehicle Mass (kg.)"].append(lap_mat[:,14][-1])
            lap_chart["Fuel Left (L)"].append(round(lap_mat[:,16][-1],3))
            lap_chart["Tire Left (%)"].append(f"%{int(100*(1.0-lap_mat[:,17][-1]))}")
            lap_chart["Tire Compound"].append(str(self.log_tire_compound[last_idx]))
            lap_chart["Avg. Brake Pedal (%)"].append(f"%{int(lap_mat[:,19].mean()*100)}")
            lap_chart["Avg. Gas Pedal (%)"].append(f"%{int(lap_mat[:,20].mean()*100)}")
            lap_chart["Avg. Neck G"].append(round(lap_mat[:,21].mean(),3))
            lap_chart["Avg. Vertical G"].append(round(lap_mat[:,22].mean(),3))
            lap_chart["Front Wing Health (%)"].append(f"%{int(lap_mat[:,23][-1])}")
            lap_chart["Transmission Health (%)"].append(f"%{int(lap_mat[:,24][-1])}")
            lap_chart["Engine Health (%)"].append(f"%{int(lap_mat[:,25][-1])}")
            lap_chart["Brake Health (%)"].append(f"%{int(lap_mat[:,26][-1])}")
            lap_chart["Driver Fatigue (%)"].append(f"%{round(lap_mat[:,27][-1]*100,1)}")
            lap_chart["Driver Confidence (%)"].append(f"%{round(((lap_mat[:,28][-1]-CAL.DRIVER.CONF_MIN)/(CAL.DRIVER.CONF_MAX-CAL.DRIVER.CONF_MIN))*100,1)}")
            lap_chart["Driver Mode"].append(int(lap_mat[:,29][-1]))
        self.save_excel_output(track,mode,laps,telemetry,lap_chart,run_tag=run_tag)
    def record_telemetry(self,track,sector_name,gear,rpm,throttle,brake,acc,consume,wear,thrust,corner_radius=0.0):
        df = self.get_downforce(track,self.speed,acc=acc)
        front_load,rear_load,_ = self.get_dynamic_wheel_load(track,self.speed,gear,rpm,throttle,brake,acc=acc,df=df)
        long_g = acc/PHY.GF
        if corner_radius > CAL.SIM.MIN_CORNER_RADIUS:
            velocity = self.speed/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER
            raw_lat_g = (velocity**2/corner_radius)/PHY.GF
            mu_eff = self.get_effective_friction_coeff()
            total_load = (front_load+rear_load)/(self.mass*PHY.GF)
            max_grip_g = mu_eff*total_load
            rem_lat_g = math.sqrt(max(PHY.MIN_VELOCITY_SENSE,(max_grip_g**2)-(long_g**2))) if abs(long_g) < max_grip_g else 0.0
            lat_g = round(min(raw_lat_g,rem_lat_g),3)
        else:
            lat_g = 0.0
        neck_g = round(math.sqrt(long_g**2+lat_g**2),2)
        if self.is_porpoising(track,self.speed,acc=acc):
            w_n = math.sqrt(self.chassis.spring_coeff/(self.mass/4.0))
            zeta = self.chassis.damping_ratio
            decay = math.exp(-zeta*w_n*(self.current_lap_time%CAL.AERO.PORP_CYCLE))
            shock_amp = ((self.speed/CAL.SIM.VERT_G_REF_SPEED)**2)*(1.0/max(zeta,CAL.AERO.PORP_DAMPING_FLOOR))*CAL.AERO.PORP_SHOCK_AMP
            vertical_g = round(1.0+(shock_amp*abs(math.sin(self.current_lap_dist*CAL.AERO.PORP_SPATIAL_FREQ))*decay),2)
        else:
            vertical_g = 1.00
        self.driver.update_fatigue(neck_g,vertical_g,(1.0/CAL.SIM.LOG_FREQ)*CAL.MODE.FATIGUE[self.chassis_mode])
        if self.log_idx >= self.max_rows:
            self.max_rows *= 2
            self.telemetry_matrix = np.pad(self.telemetry_matrix,((0,self.max_rows-self.log_idx),(0,0)),mode='constant')
            self.log_sector.extend([None]*(self.max_rows-self.log_idx))
            self.log_tire_compound.extend([None]*(self.max_rows-self.log_idx))
            self.log_tire_state.extend([None]*(self.max_rows-self.log_idx))
        idx = self.log_idx
        self.telemetry_matrix[idx,0] = int(self.current_lap)
        self.telemetry_matrix[idx,1] = round(self.weather_seq[self.current_lap-1],3)
        self.telemetry_matrix[idx,2] = round(self.current_lap_dist,2)
        self.telemetry_matrix[idx,3] = round(self.current_lap_time,2)
        self.telemetry_matrix[idx,4] = int(self.speed)
        self.telemetry_matrix[idx,5] = int(rpm)
        self.telemetry_matrix[idx,6] = int(gear)
        self.telemetry_matrix[idx,7] = round(acc,3)
        self.telemetry_matrix[idx,8] = int(thrust)
        self.telemetry_matrix[idx,9] = int(self.get_drag(track,self.speed,df=df))
        self.telemetry_matrix[idx,10] = int(df)
        self.telemetry_matrix[idx,11] = int(front_load)
        self.telemetry_matrix[idx,12] = int(rear_load)
        self.telemetry_matrix[idx,13] = round(self.get_ride_height(track,self.speed,acc=acc),7)
        self.telemetry_matrix[idx,14] = int(self.mass)
        self.telemetry_matrix[idx,15] = round(consume,9)
        self.telemetry_matrix[idx,16] = round(self.tank.current_volume*PHY.FIXED_LITER_TO_CUBIC_METER_CONVERSION_MULTIPLIER,3)
        self.telemetry_matrix[idx,17] = wear
        self.telemetry_matrix[idx,18] = int(self.brakes.temp)
        self.telemetry_matrix[idx,19] = brake
        self.telemetry_matrix[idx,20] = throttle
        self.telemetry_matrix[idx,21] = round(neck_g,3)
        self.telemetry_matrix[idx,22] = round(vertical_g,3)
        self.telemetry_matrix[idx,23] = self.chassis.front_wing_health
        self.telemetry_matrix[idx,24] = self.transmission.health
        self.telemetry_matrix[idx,25] = self.engine.health
        self.telemetry_matrix[idx,26] = self.brakes.health
        self.telemetry_matrix[idx,27] = self.driver.fatigue
        self.telemetry_matrix[idx,28] = self.driver.confidence
        self.telemetry_matrix[idx,29] = int(self.driving_mode)
        self.log_sector[idx] = str(sector_name)
        self.log_tire_compound[idx] = str(self.tire.spec)
        self.log_tire_state[idx] = str(self.tire.temp_state)
        self.log_idx += 1
    def start_realtime_pit_box(self,track,team_pit_busy_until=0.0):
        discipline = self.crew.sporting_director_pit_crew_discipline
        self.pit_old_spec = self.tire.spec
        base_time = CAL.PIT.STOP_TIME_AVG+(((REG.PERSONNEL.CREW_RATING_RANGE[1]+1)-discipline)/(REG.PERSONNEL.CREW_RATING_RANGE[1]+1))*(CAL.PIT.STOP_TIME_AVG/CAL.PIT.DISCIPLINE_DIV)
        rng_time = random.uniform(-(CAL.PIT.STOP_TIME_AVG/CAL.PIT.RNG_VAR_DIV),+(CAL.PIT.STOP_TIME_AVG/CAL.PIT.RNG_VAR_DIV))
        action_time = base_time+rng_time
        error_prob = (((REG.PERSONNEL.CREW_RATING_RANGE[1]+1)-discipline)/(REG.PERSONNEL.CREW_RATING_RANGE[1]+1))*CAL.PIT.MAX_ERR_PROB
        self.pit_blunder_msg = ""
        if random.random() < error_prob:
            penalty = random.uniform(CAL.PIT.ERR_PENALTY_RANGE[0],CAL.PIT.ERR_PENALTY_RANGE[1])
            action_time += penalty
            reasons = ["Wheel Gun Jammed","Stripped Wheel Nut","Mechanic Dropped The Wheel","Front Jack Slipped"]
            self.pit_blunder_msg = f" & Err: {random.choice(reasons)} +{round(penalty,1)} s."
        self.pit_wing_msg = ""
        if self.chassis.front_wing_health < 100.0:
            replaced,no_spare_dnf = self.replace_front_wing()
            if no_spare_dnf:
                return None,True
            if replaced:
                wing_time = CAL.PIT.WING_TIME_AVG+(((REG.PERSONNEL.CREW_RATING_RANGE[1]+1)-discipline)/(REG.PERSONNEL.CREW_RATING_RANGE[1]+1))*CAL.PIT.WING_TIME_AVG+random.uniform(-CAL.PIT.WING_TIME_AVG,+CAL.PIT.WING_TIME_AVG)
                action_time += wing_time
                self.pit_wing_msg = f" & Wing Replacement ({self.crew.spare_front_wings} Left)"
        stack_wait = max(0.0,team_pit_busy_until-self.race_time)
        if stack_wait > CAL.PIT.DOUBLE_STACK_THRESH:
            self.pit_blunder_msg = f" & Double-Stack +{round(stack_wait,1)} s.{self.pit_blunder_msg}"
        self.pit_action_time = round(action_time+stack_wait,1)
        self.pit_wait_timer = self.pit_action_time
        self.speed = 0.0
        return self.race_time+self.pit_wait_timer,False
    def finish_realtime_pit_box(self,track):
        self.consume_tire_set(self.planned_pit_compound,is_used=self.planned_pit_is_used,save_old=(self.session_mode == "Race"))
        self.stint_start_lap = self.current_lap
        self.strategy_delay_laps = 0
        self.strategy_delay_locked = False
        self.pit_stops += 1
        if self.tire.spec in REG.TIRE.DRY_LABELS:
            self.used_dry_compounds.add(self.tire.spec)
        self.driver.active_mistake_timer = 0.0
        self.lockup_compromise = False
        new_mu = self.get_effective_friction_coeff(use_perceived=False)
        self.driver.perceived_mu = round((self.driver.perceived_mu*(1.0-CAL.PIT.PERCEPTION_SNAP))+(new_mu*CAL.PIT.PERCEPTION_SNAP),3)
        next_seg = self.track_segments[1%len(self.track_segments)]
        if next_seg["Type"] == "Corner":
            t1_safe = self.get_max_cornering_speed(track,next_seg["Radius"],use_perceived=False)
            self.speed = min(REG.SPORT.PIT_LANE_SPEED,t1_safe)
        else:
            self.speed = REG.SPORT.PIT_LANE_SPEED
        self.current_gear,_ = self.estimate_gear_and_RPM(self.speed)
        used_tag = f" [Used %{int(100*(1.0-self.tire.wear*CAL.TIRE.WEAR_MULT))}]" if self.planned_pit_is_used else ""
        msg = f"🔧 Lap {int(self.current_lap):02d} | {self.driver.name} {self.driver.number} ({self.constructor}) | {self.pit_old_spec} To {self.tire.spec}{used_tag}{self.pit_wing_msg} In {self.pit_action_time} s{self.pit_blunder_msg}"
        self.pit_call = False
        self.planned_pit_compound = None
        self.planned_pit_is_used = False
        self.in_pit = False
        return msg
    def load_fuel(self,track,mode,laps):
        orig_tire = self.tire
        orig_theat = self.tire.heat_index
        orig_twear = self.tire.wear
        orig_tstate = self.tire.temp_state
        orig_w0 = self.weather_seq[0]
        orig_speed = self.speed
        orig_gear = self.current_gear
        orig_shift = getattr(self,"shift_timer",0.0)
        orig_dist = self.current_lap_dist
        orig_time = self.current_lap_time
        orig_lap = self.current_lap
        orig_btemp = self.brakes.temp
        orig_ehealth = self.engine.health
        orig_status = self.status
        self.calibrating = True
        self.status = "Running"
        self.finished = False
        self.reaction_timer = 0.0
        self.wheelspin_timer = 0.0
        self.pit_wait_timer = 0.0
        self.pit_call = False
        self.overtake_cooldown = 0.0
        self.battle_timer = 0.0
        self.battle_mult = 1.0
        self.victim_cooldown = 0.0
        self.blue_flag_timer = 0.0
        self.enable_telemetry = False
        self.track_segments = [self.parse_segment(raw) for raw in track.map]
        w_avg = sum(self.weather_seq[:laps])/max(1,laps)
        self.weather_seq[0] = w_avg
        if RUBBER == "Authentic":
            if w_avg < ((CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/CAL.WEATHER.DRY_THRESH_DIV):
                self.tire = copy.deepcopy(C1)
            elif w_avg < ((CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_EXTREME_WET)/2):
                self.tire = copy.deepcopy(C3)
            else:
                self.tire = copy.deepcopy(C4)
        self.tank.current_volume = CAL.FUEL.CAL_RACE_VOL if mode != "Qualifying" else CAL.FUEL.CAL_QUALI_VOL
        self.tire.heat_index = ((CAL.TIRE.OPT_WINDOW[0]+CAL.TIRE.OPT_WINDOW[1])/2.0) if mode != "Qualifying" else CAL.TIRE.PREHEAT
        self.tire.wear = ((CAL.STRATEGY.MAX_SAFE_WEAR*CAL.FUEL.CAL_TIRE_WEAR)/CAL.TIRE.WEAR_MULT) if mode != "Qualifying" else 0.0
        self.brakes.temp = REG.BRAKE.STEEL_MILESTONES[1]
        self.engine.health = CAL.FUEL.CAL_ENG_HEALTH if mode != "Qualifying" else 100.0
        self.current_lap = 1
        self.current_gear = CAL.FUEL.CAL_START_GEAR
        self.shift_timer = 0.0
        self.speed = CAL.FUEL.CAL_START_SPEED
        self.current_lap_dist = 0.0
        self.current_lap_time = 0.0
        self.prepare_segment(track,len(self.track_segments)-1,mode,laps)
        while len(self.step_tick(track,mode,laps)) == 0:
            pass
        start_vol = CAL.FUEL.CAL_MEAS_VOL if mode != "Qualifying" else (CAL.FUEL.CAL_QUALI_VOL*CAL.FUEL.CAL_QUALI_MEAS_MULT)
        self.tank.current_volume = start_vol
        self.current_lap_dist = 0.0
        self.current_lap_time = 0.0
        for seg_i in range(len(self.track_segments)):
            self.prepare_segment(track,seg_i,mode,laps)
            while len(self.step_tick(track,mode,laps)) == 0:
                pass
        est_fuel_m3_lap = start_vol-self.tank.current_volume
        self.calibrated_lap_dist = self.current_lap_dist
        self.calibrating = False
        self.tire.heat_index = CAL.TIRE.PREHEAT
        self.tire.wear = 0.0
        self.tire.temp_state = "Cold"
        self.tire = orig_tire
        self.tire.heat_index = orig_theat
        self.tire.wear = orig_twear
        self.tire.temp_state = orig_tstate
        self.weather_seq[0] = orig_w0
        self.speed = orig_speed
        self.current_gear = orig_gear
        self.shift_timer = orig_shift
        self.current_lap_dist = orig_dist
        self.current_lap_time = orig_time
        self.current_lap = orig_lap
        self.brakes.temp = orig_btemp
        self.engine.health = orig_ehealth
        self.status = orig_status
        safety_margin = CAL.FUEL.QUALI_MARGIN_L if mode == "Qualifying" else max(CAL.FUEL.MIN_RACE_MARGIN_L,CAL.FUEL.RACE_MARGIN_L)
        optimal_load_L = math.ceil((est_fuel_m3_lap*PHY.FIXED_LITER_TO_CUBIC_METER_CONVERSION_MULTIPLIER*laps)+safety_margin)
        self.tank.current_volume = min(REG.FUEL.TANK_VOLUME,optimal_load_L)/PHY.FIXED_LITER_TO_CUBIC_METER_CONVERSION_MULTIPLIER
        self.starting_fuel = self.tank.current_volume
        self.total_race_dist = laps*self.calibrated_lap_dist
        print(f"📡 {self.driver.name} {self.driver.number} ({self.constructor}) ✅ Pitwall: Loaded {self.tank.current_volume*PHY.FIXED_LITER_TO_CUBIC_METER_CONVERSION_MULTIPLIER:.1f}L for {laps} laps.")
    def init_session_state(self,track,mode,laps,grid_pos=1,weather_seq=None,enable_telemetry=False,reset_alloc=False,standing_start=True):
        self.session_mode = mode
        if weather_seq is not None:
            self.weather_seq = list(weather_seq)
        self.init_strategy_profile()
        if reset_alloc or self.tire_alloc is None:
            self.init_tire_allocation(mode)
        self.set_driving_mode(100 if mode == "Qualifying" else 200)
        self.aero_drag_mult = 1.0
        self.aero_df_mult = 1.0
        self.dirty_air_factor = 0.0
        self.status = "Running"
        self.finished = False
        self.finish_time = None
        self.laps_completed = 0
        self.lap_times_map = {}
        self.best_lap_raw = None
        self.best_lap_num = None
        self.best_compound = None
        self.top_speed = 0
        self.pit_stops = 0
        self.overtakes = 0
        self.overtake_cooldown = 0.0
        self.battle_timer = 0.0
        self.battle_mult = 1.0
        self.victim_cooldown = 0.0
        self.chain_passes = 0
        self.penalty_sec = 0
        self.blue_flag_timer = 0.0
        grid_horizon = max(1,min(self.strategy_lookahead,laps))
        early_wet_avg = sum(self.weather_seq[:grid_horizon])/grid_horizon
        ws = self.weather_seq[0]
        dry_thresh = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/CAL.WEATHER.DRY_THRESH_DIV
        wet_thresh = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_EXTREME_WET)/2.0
        if RUBBER == "Authentic":
            if mode == "Qualifying":
                ref_w = max(ws,early_wet_avg)
                if ref_w >= wet_thresh: target_spec = "Wet"
                elif ref_w >= dry_thresh: target_spec = "Intermediate"
                else: target_spec = "Soft"
            else:
                if ws >= wet_thresh: target_spec = "Wet"
                elif ws >= dry_thresh: target_spec = "Soft" if early_wet_avg < (dry_thresh*CAL.STRATEGY.START_DRY_GAMBLE_MULT) else "Intermediate"
                else: target_spec = "Intermediate" if early_wet_avg >= (dry_thresh*CAL.STRATEGY.START_WET_GAMBLE_MULT) else "Soft"
        else: target_spec = RUBBER
        start_pick,is_used = self.pick_available_compound(target_spec,allow_used=(mode == "Race"))
        if start_pick is None:
            self.status = "Finished (Allocation Spent)"
            return False
        self.consume_tire_set(start_pick,is_used=is_used,save_old=False)
        self.load_fuel(track,mode,laps)
        self.driver.reset_state(self.get_effective_friction_coeff(use_perceived=False))
        self.track_segments = [self.parse_segment(raw) for raw in track.map]
        self.lap_length_m = round(sum(s["Length"] for s in self.track_segments),2)
        self.grid_pos = grid_pos
        grid_offset = -((grid_pos-1)*CAL.RACE.GRID_SPACING_M) if standing_start else 0.0
        self.current_lap = 1
        self.current_lap_dist = grid_offset
        self.current_lap_time = 0.0
        self.total_dist = grid_offset
        self.race_time = 0.0
        self.speed = 0.0
        self.current_gear = 1
        self.shift_timer = 0.0
        self.lockup_compromise = False
        if standing_start:
            r_lo,r_hi = CAL.RACE.LAUNCH_REACTION_RANGE
            react_skill = (self.driver.val_consistency+self.driver.val_aggression)*0.5
            self.reaction_timer = round(r_hi-(react_skill*(r_hi-r_lo))+random.uniform(-CAL.RACE.LAUNCH_REACTION_JITTER,CAL.RACE.LAUNCH_REACTION_JITTER),3)
            self.reaction_timer = max(CAL.RACE.LAUNCH_REACTION_MIN,self.reaction_timer)
            ws_prob = CAL.RACE.LAUNCH_WHEELSPIN_PROB*(CAL.RACE.LAUNCH_WHEELSPIN_BASE-(CAL.RACE.LAUNCH_WHEELSPIN_CONS_SCALE*self.driver.val_consistency))
            self.wheelspin_timer = CAL.RACE.LAUNCH_WHEELSPIN_DUR if random.random() < ws_prob else 0.0
        else:
            self.reaction_timer = 0.0
            self.wheelspin_timer = 0.0
        self.in_pit = False
        self.pit_call = False
        self.planned_pit_compound = None
        self.planned_pit_is_used = False
        self.pit_wait_timer = 0.0
        self.pit_action_time = 0.0
        self.pit_old_spec = None
        self.pit_wing_msg = ""
        self.pit_blunder_msg = ""
        self.stint_start_lap = 1
        self.wet_session_triggered = self.weather_seq[0] >= CAL.STRATEGY.WET_WAIVER_THRESH
        self.used_dry_compounds = {self.tire.spec} if self.tire.spec in REG.TIRE.DRY_LABELS else set()
        self.compound_wear_samples = {"Soft":[],"Hard":[],"Intermediate":[],"Wet":[]}
        self.clean_lap_times = []
        if mode == "Free Practice":
            self.pit_call,planned = self.evaluate_pit_strategy(track,mode,laps)
            if self.pit_call:
                resolved,is_used = self.pick_available_compound(planned,allow_used=False)
                if resolved is None:
                    self.status = "Finished (Allocation Spent)"
                    self.pit_call = False
                    return False
                self.planned_pit_compound = resolved
                self.planned_pit_is_used = is_used
        self.lap_pitted = self.pit_call
        self.lap_start_spec = self.tire.spec
        self.lap_start_wear = 0.0
        self.enable_telemetry = enable_telemetry
        log_freq = max(1,int((1.0/DT)/CAL.SIM.LOG_FREQ))
        self.max_rows = int(laps*CAL.SIM.LOG_LAP_BUFFER_SEC*log_freq)+CAL.SIM.LOG_ROW_PADDING if enable_telemetry else 1
        self.log_idx = 0
        self.telemetry_matrix = np.zeros((self.max_rows,30),dtype=np.float64) if enable_telemetry else None
        self.log_sector = [None]*self.max_rows if enable_telemetry else None
        self.log_tire_compound = [None]*self.max_rows if enable_telemetry else None
        self.log_tire_state = [None]*self.max_rows if enable_telemetry else None
        self.prepare_segment(track,0,mode,laps,is_lap1_grid=standing_start)
        return True
    def run_stint(self,track,mode,laps,run_tag=None):
        ready = self.init_session_state(track,mode,laps,grid_pos=1,weather_seq=self.weather_seq,enable_telemetry=(TELEMETRY_OUTPUT or SAFETY_OUTPUT),reset_alloc=False,standing_start=False)
        if not ready:
            print(f"📡 {self.driver.name} {self.driver.number} ({self.constructor}) Pitwall: Allocation spent, unable to roll out.")
            return {
                "car": self,
                "driver": self.driver.name,
                "number": self.driver.number,
                "constructor": self.constructor,
                "best_lap_raw": None,
                "best_lap": "No Time",
                "best_compound": None,
                "best_lap_num": None,
                "laps": 0,
                "top_speed": 0,
                "status": self.status,
                "tire_alloc": dict(self.tire_alloc) if self.tire_alloc is not None else None
            }
        ws,wmax,wmin = self.weather_seq[0],max(self.weather_seq),min(self.weather_seq)
        dry_thresh = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/CAL.WEATHER.DRY_THRESH_DIV
        wet_thresh = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_EXTREME_WET)/2.0
        if wmax-ws > (CAL.WEATHER.MEAN_WET/CAL.WEATHER.TREND_DIV): w_msg = random.choice(weather_report_authentic_dry)
        elif ws-wmin > (CAL.WEATHER.MEAN_WET/CAL.WEATHER.TREND_DIV): w_msg = random.choice(weather_report_authentic_wet)
        elif wmax < dry_thresh: w_msg = random.choice(weather_report_dry)
        elif wmax < wet_thresh: w_msg = random.choice(weather_report_wet)
        else: w_msg = random.choice(weather_report_extreme_wet)
        run_label = f"{mode} ({run_tag})" if run_tag else mode
        print(f"📡 {self.driver.name} {self.driver.number} ({self.constructor}) ✅ Pitwall: Pit-wall telemetry loggers are live—we're recording every sector and sensor for the post-session sheet\n📡 {self.driver.name} {self.driver.number} ({self.constructor}) {w_msg}" if TELEMETRY_OUTPUT else f"📡 {self.driver.name} {self.driver.number} ({self.constructor}) ❌ Pitwall: Telemetry recorders are off for this run—drive by feel and give us clean feedback over the radio.\n📡 {self.driver.name} {self.driver.number} ({self.constructor}) {w_msg}")
        print(f"🏁 Lap 00 | {self.driver.name} {self.driver.number} ({self.constructor}) | {run_label} Stint In {track.GP}")
        while self.status == "Running" and not self.finished:
            events = self.step_tick(track,mode,laps)
            for ev in events:
                kind = ev[0]
                if kind in ("pit_done","alloc_spent"):
                    print(ev[1])
                elif kind in ("incident","dnf"):
                    print(ev[2])
                elif kind == "lap_done":
                    comp_lap,lap_raw = ev[1],ev[2]
                    cwp = int(self.weather_seq[comp_lap-1]*100)
                    tlp = int(max(0,int(100*(1.0-(self.tire.wear*CAL.TIRE.WEAR_MULT)))))
                    print(f"🏁 Lap {comp_lap:02d} | {self.driver.name} {self.driver.number} ({self.constructor}) | Laptime: {self.format_time(lap_raw)} | Track Wetness: %{cwp:02d} | Compound: {self.tire.spec[0]} | Compound Left: %{tlp:02d} | Fuel Left: {round(self.tank.current_volume*PHY.FIXED_LITER_TO_CUBIC_METER_CONVERSION_MULTIPLIER,4):08.4f}L")
        self.export_telemetry(track,mode,laps,run_tag=run_tag)
        return {
            "car": self,
            "driver": self.driver.name,
            "number": self.driver.number,
            "constructor": self.constructor,
            "best_lap_raw": self.best_lap_raw,
            "best_lap": self.format_time(self.best_lap_raw) if self.best_lap_raw is not None else "No Time",
            "best_compound": self.best_compound,
            "best_lap_num": self.best_lap_num,
            "laps": self.laps_completed,
            "top_speed": self.top_speed,
            "status": self.status,
            "tire_alloc": dict(self.tire_alloc) if self.tire_alloc is not None else None
        }
    def prepare_segment(self,track,seg_idx,mode,laps,is_lap1_grid=False,sc_active=False):
        is_cal = getattr(self,"calibrating",False)
        use_perc = not is_cal
        segs = self.track_segments
        n = len(segs)
        seg = segs[seg_idx]
        next_seg = segs[(seg_idx+1)%n]
        dist_to_next = 0.0
        if next_seg["Type"] == "Corner":
            target_speed = self.get_max_cornering_speed(track,next_seg["Radius"],use_perceived=use_perc)
        else:
            dist_to_next = next_seg["Length"]
            look_seg = segs[(seg_idx+2)%n]
            if look_seg["Type"] == "Corner":
                target_speed = self.get_max_cornering_speed(track,look_seg["Radius"],use_perceived=use_perc)
            else:
                target_speed = CAL.SIM.UNRESTRICTED_SPEED
        is_pit_seg = (not is_cal) and (seg_idx == 0 and self.pit_call)
        self.seg_idx = seg_idx
        self.seg_start_dist = 0.0 if is_lap1_grid else self.current_lap_dist
        self.seg_length = seg["Length"]
        self.seg_name = "Pit Lane" if is_pit_seg else seg["Name"]
        self.seg_type = seg["Type"]
        self.seg_radius = seg.get("Radius",0.0)
        self.seg_is_pit = is_pit_seg
        self.in_pit = is_pit_seg
        self.seg_target_speed = REG.SPORT.PIT_LANE_SPEED if is_pit_seg else target_speed
        self.seg_dist_to_next = 0.0 if is_pit_seg else dist_to_next
        self.seg_ticks = 0
        self.seg_brake_dist = 0.0
        self.seg_coast_dist = 0.0
        self.seg_lockup_checked = False
        self.seg_lockup_timer = 0.0
        self.seg_offtrack = False
        self.seg_exit_snap_checked = False
        self.seg_extra_wear = 0.0
        self.seg_extra_heat = 0.0
        self.seg_weather_mismatch = 0.0 if (is_cal or is_pit_seg) else self.get_tire_weather_mismatch()
        events = []
        if self.seg_type == "Straight":
            if not is_cal and not is_pit_seg and not sc_active:
                sigma = CAL.MISTAKE.BRAKE_SIGMA_BASE+((1.0-self.driver.val_consistency)*CAL.MISTAKE.BRAKE_SIGMA_CONS)+(self.driver.fatigue*CAL.MISTAKE.BRAKE_SIGMA_FAT)
                bias = -(self.driver.val_aggression-0.5)*CAL.MISTAKE.BRAKE_AGG_BIAS*(1.0-(self.driver.val_consistency*CAL.MISTAKE.BRAKE_CONS_DAMP))*(1.0-self.seg_weather_mismatch)
                raw_err = random.gauss(bias,sigma)
                brake_error_m = max(-sigma*CAL.MISTAKE.BRAKE_SIGMA_CLIP,min(sigma*CAL.MISTAKE.BRAKE_SIGMA_CLIP,raw_err))+(self.seg_weather_mismatch*CAL.MISMATCH.EARLY_BRAKE_M)+CAL.MODE.BRAKE_BIAS_M[self.chassis_mode]
                if self.seg_target_speed < CAL.SIM.UNRESTRICTED_SPEED:
                    mismatch = self.driver.get_balance_mismatch(self.handling_balance)
                    lapse_prob = CAL.MISTAKE.LAPSE_BASE_PROB*(1.0+((1.0-self.driver.val_consistency)*CAL.MISTAKE.LAPSE_CONS_W)+(self.driver.val_aggression*CAL.MISTAKE.LAPSE_AGG_W)+(self.driver.fatigue*CAL.MISTAKE.LAPSE_FAT_W)+(mismatch*CAL.DRIVER.BAL_ERROR_SCALE))*(1.0-(self.seg_weather_mismatch*CAL.MISMATCH.LAPSE_DAMPING))*CAL.MODE.RISK[self.chassis_mode]
                    if random.random() < lapse_prob:
                        brake_error_m = -random.uniform(CAL.MISTAKE.LAPSE_ERROR_RANGE[0],CAL.MISTAKE.LAPSE_ERROR_RANGE[1])
                        self.driver.incidents["lapse"] += 1
                self.seg_brake_error_m = brake_error_m
            else:
                self.seg_brake_error_m = 0.0
        else:
            actual_corner_speed = self.get_max_cornering_speed(track,self.seg_radius,use_perceived=False)
            self.seg_actual_corner_speed = actual_corner_speed
            self.seg_target_corner_speed = actual_corner_speed if is_cal else self.get_max_cornering_speed(track,self.seg_radius,use_perceived=True)
            self.seg_apex_dist = self.seg_length*CAL.DRIVER.APEX_RATIO
            if is_cal:
                return events
            if getattr(self,"lockup_compromise",False):
                self.seg_target_corner_speed *= CAL.MISTAKE.APEX_SPEED_PEN
                self.lockup_compromise = False
            effective_excess = self.speed-actual_corner_speed-self.driver.val_entry_tolerance
            overspeed_ratio = effective_excess/max(CAL.MISTAKE.SPEED_DENOM_FLOOR,actual_corner_speed)
            if overspeed_ratio >= CAL.MISTAKE.CRASH_THRESH:
                crash_prob = min(CAL.MISTAKE.CRASH_MAX_PROB,CAL.MISTAKE.CRASH_BASE_PROB+(overspeed_ratio-CAL.MISTAKE.CRASH_THRESH)*CAL.MISTAKE.CRASH_OVERSPEED_SCALE)
                if random.random() < crash_prob:
                    self.chassis.front_wing_health = REG.CHASSIS.FW_HEALTH_STATES[2]
                    self.status = f"❌ Lap {int(self.current_lap):02d} | {self.driver.name!s} {self.driver.number!s} ({self.constructor!s}) | DNF: Driver Error (Crash At {self.seg_name})"
                    events.append(("dnf","crash",self.status))
                    return events
                else:
                    wing_msg = ""
                    if random.random() < CAL.MISTAKE.CLIP_WING_PROB:
                        if self.chassis.front_wing_health == REG.CHASSIS.FW_HEALTH_STATES[0]:
                            self.chassis.front_wing_health = REG.CHASSIS.FW_HEALTH_STATES[1]
                        else:
                            self.chassis.front_wing_health = REG.CHASSIS.FW_HEALTH_STATES[2]
                        wing_msg = " Damaged Front Wing."
                    self.driver.active_mistake_timer = CAL.MISTAKE.OFFTRACK_DUR_RANGE[1]
                    self.seg_offtrack = True
                    self.driver.lap_offtrack = True
                    self.driver.lap_mistakes += 1
                    self.driver.incidents["l5"] += 1
                    self.driver.update_confidence(-CAL.DRIVER.CONF_OFFTRACK_DROP)
                    events.append(("incident","clip",f"❓ Lap {int(self.current_lap):02d} | {self.driver.name} {self.driver.number} ({self.constructor}) | Clipped Barrier At {self.seg_name}.{wing_msg}"))
            elif overspeed_ratio >= CAL.MISTAKE.OFFTRACK_THRESH:
                self.driver.active_mistake_timer = round(random.uniform(CAL.MISTAKE.OFFTRACK_DUR_RANGE[0],CAL.MISTAKE.OFFTRACK_DUR_RANGE[1]),2)
                self.seg_offtrack = True
                self.driver.lap_offtrack = True
                w_now = self.weather_seq[self.current_lap-1]
                dry_thresh = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/CAL.WEATHER.DRY_THRESH_DIV
                wet_ratio = min(1.0,w_now/max(dry_thresh,1e-6))
                self.seg_extra_wear += round(CAL.MISTAKE.OFFTRACK_WEAR*(1.0-wet_ratio)+(CAL.MISTAKE.OFFTRACK_WET_WEAR*wet_ratio),4)
                self.driver.lap_mistakes += 1
                self.driver.incidents["l4"] += 1
                self.driver.update_confidence(-CAL.DRIVER.CONF_OFFTRACK_DROP)
                events.append(("incident","offtrack",f"❓ Lap {int(self.current_lap):02d} | {self.driver.name} {self.driver.number} ({self.constructor}) | Ran Off-Track At {self.seg_name}"))
            elif overspeed_ratio >= CAL.MISTAKE.APEX_MISS_THRESH:
                self.seg_target_corner_speed *= CAL.MISTAKE.APEX_SPEED_PEN
                self.driver.lap_minor_mistakes += 1
                self.driver.incidents["l1"] += 1
        return events
    def step_tick(self,track,mode,laps,speed_cap=None,team_pit_busy_until=0.0,sc_active=False,finish_after_lap=False):
        events = []
        is_cal = getattr(self,"calibrating",False)
        use_perc = not is_cal
        if not is_cal and (self.status != "Running" or self.finished):
            return events
        if not is_cal:
            if self.reaction_timer > 0.0:
                self.reaction_timer = max(0.0,self.reaction_timer-DT)
                self.current_lap_time += DT
                self.race_time += DT
                return events
            if self.pit_wait_timer > 0.0:
                self.pit_wait_timer = max(0.0,self.pit_wait_timer-DT)
                self.current_lap_time += DT
                self.race_time += DT
                if self.pit_wait_timer <= 0.0:
                    msg = self.finish_realtime_pit_box(track)
                    events.append(("pit_done",msg))
                    next_idx = (self.seg_idx+1)%len(self.track_segments)
                    events.extend(self.prepare_segment(track,next_idx,mode,laps,sc_active=sc_active))
                return events
            if self.overtake_cooldown > 0.0:
                self.overtake_cooldown = max(0.0,self.overtake_cooldown-DT)
            if self.battle_timer > 0.0:
                self.battle_timer = max(0.0,self.battle_timer-DT)
                if self.battle_timer <= 0.0:
                    self.battle_mult = 1.0
                    self.chain_passes = 0
            if self.victim_cooldown > 0.0:
                self.victim_cooldown = max(0.0,self.victim_cooldown-DT)
            if self.blue_flag_timer > 0.0:
                self.blue_flag_timer = max(0.0,self.blue_flag_timer-DT)
        scan_freq = max(1,int((1.0/DT)/CAL.SIM.RADAR_SCAN_FREQ))
        log_freq = max(1,int((1.0/DT)/CAL.SIM.LOG_FREQ))
        self.update_gearbox(self.speed)
        gear,rpm = self.get_gear_and_RPM(self.speed)
        if not is_cal and self.seg_ticks%scan_freq == 0:
            self.driver.update_perception(self.get_effective_friction_coeff(use_perceived=False),self.handling_balance)
        if self.seg_type == "Straight":
            remaining_distance = self.seg_length-(self.current_lap_dist-self.seg_start_dist)
            if self.seg_is_pit:
                if self.speed > self.seg_target_speed+CAL.PIT.LIMITER_HARD_MARGIN:
                    throttle,brake = 0.0,1.0
                elif self.speed > self.seg_target_speed+CAL.PIT.LIMITER_TOL:
                    throttle,brake = 0.0,CAL.PIT.LIMITER_BRAKE
                elif self.speed < self.seg_target_speed-CAL.PIT.LIMITER_TOL:
                    throttle,brake = CAL.PIT.LIMITER_ACCEL,0.0
                else:
                    throttle,brake = CAL.PIT.LIMITER_CRUISE,0.0
            else:
                if self.speed > self.seg_target_speed:
                    if remaining_distance+self.seg_dist_to_next <= max((self.seg_length+self.seg_dist_to_next)*CAL.DRIVER.APEX_RATIO,CAL.SIM.RADAR_LOOKAHEAD) and (self.seg_ticks%scan_freq == 0 or self.seg_brake_dist == 0.0):
                        self.seg_brake_dist = self.get_braking_distance(track,self.speed,gear,rpm,self.seg_target_speed,use_perceived=use_perc)
                        if self.seg_weather_mismatch > 0.0:
                            self.seg_brake_dist = round(self.seg_brake_dist*(1.0+(self.seg_weather_mismatch*CAL.MISMATCH.BRAKE_MARGIN)),1)
                        if not is_cal and self.current_lap >= CAL.FUEL.LICO_MIN_LAP and mode != "Qualifying":
                            lap_d = getattr(self,"calibrated_lap_dist",self.lap_length_m)
                            current_overall_dist = max(1.0,((self.current_lap-1)*lap_d)+max(0.0,self.current_lap_dist))
                            rem_overall_dist = max(1.0,self.total_race_dist-current_overall_dist)
                            consumed_fuel = self.starting_fuel-self.tank.current_volume
                            proj_req = (consumed_fuel/current_overall_dist)*rem_overall_dist
                            avail_fuel = max(0.0,self.tank.current_volume-CAL.FUEL.RESERVE_BUFFER)
                            if proj_req > avail_fuel:
                                severity = min(1.0,((proj_req-avail_fuel)/max(PHY.MIN_VELOCITY_SENSE,avail_fuel))*CAL.FUEL.LICO_SEV_MULT)
                                self.seg_coast_dist = (self.speed/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER)*CAL.FUEL.LICO_TIME_MULT*severity
                            else:
                                self.seg_coast_dist = 0.0
                else:
                    self.seg_brake_dist = 0.0
                    self.seg_coast_dist = 0.0
                effective_brake_dist = max(0.0,self.seg_brake_dist+self.seg_brake_error_m)
                if remaining_distance+self.seg_dist_to_next <= effective_brake_dist and self.speed > self.seg_target_speed:
                    throttle,brake = 0.0,1.0
                    if not is_cal and self.driver.active_mistake_timer > 0.0:
                        self.driver.active_mistake_timer = max(0.0,self.driver.active_mistake_timer-DT)
                    if not is_cal and not self.seg_lockup_checked and (self.speed-self.seg_target_speed) >= CAL.MISTAKE.LOCKUP_MIN_DV:
                        self.seg_lockup_checked = True
                        real_mu = self.get_effective_friction_coeff(use_perceived=False)
                        wetness = self.weather_seq[self.current_lap-1]
                        cold_or_wet = (self.tire.temp_state == "Cold") or (wetness >= ((CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/CAL.WEATHER.DRY_THRESH_DIV))
                        late_braking = self.seg_brake_error_m < 0.0
                        overconfident_grip = self.driver.perceived_mu > real_mu
                        if (late_braking and cold_or_wet) or (late_braking and overconfident_grip):
                            lockup_prob = CAL.MISTAKE.LOCKUP_BASE_PROB*(CAL.MISTAKE.LOCKUP_RISK_OFFSET+((1.0-self.driver.val_consistency)*CAL.MISTAKE.LOCKUP_CONS_W)+(self.driver.fatigue*CAL.MISTAKE.LOCKUP_FAT_W)+(self.driver.val_aggression*CAL.MISTAKE.LOCKUP_AGG_W)+(CAL.MISTAKE.LOCKUP_COLD_WET_W if cold_or_wet else 0.0))*CAL.MODE.RISK[self.chassis_mode]
                            if random.random() < lockup_prob:
                                self.seg_lockup_timer = CAL.MISTAKE.LOCKUP_DUR
                                self.seg_extra_wear += CAL.MISTAKE.LOCKUP_WEAR
                                self.seg_extra_heat += CAL.MISTAKE.LOCKUP_HEAT
                                self.driver.lap_mistakes += 1
                                self.lockup_compromise = True
                                self.driver.incidents["l2"] += 1
                                self.driver.update_confidence(-CAL.DRIVER.CONF_LOCKUP_DROP)
                    if self.seg_lockup_timer > 0.0:
                        self.seg_lockup_timer = max(0.0,self.seg_lockup_timer-DT)
                        brake = CAL.MISTAKE.LOCKUP_BRAKE_EFF
                elif not is_cal and self.driver.active_mistake_timer > 0.0:
                    self.driver.active_mistake_timer = max(0.0,self.driver.active_mistake_timer-DT)
                    if self.speed < CAL.MISTAKE.MIN_RECOVERY_SPEED:
                        self.driver.active_mistake_timer = 0.0
                        throttle,brake = self.get_throttle_limit(track,self.speed,gear,rpm,use_perceived=True),0.0
                    else:
                        throttle,brake = 0.0,0.0
                elif remaining_distance+self.seg_dist_to_next <= (effective_brake_dist+self.seg_coast_dist) and self.speed > self.seg_target_speed:
                    throttle,brake = 0.0,0.0
                else:
                    throttle,brake = self.get_throttle_limit(track,self.speed,gear,rpm,use_perceived=use_perc),0.0
        else:
            distance_in_corner = self.current_lap_dist-self.seg_start_dist
            rem_dist = (self.seg_length-distance_in_corner)+self.seg_dist_to_next
            if not is_cal and self.driver.active_mistake_timer > 0.0:
                self.driver.active_mistake_timer = max(0.0,self.driver.active_mistake_timer-DT)
                if self.speed > self.seg_target_speed and rem_dist <= CAL.SIM.CORNER_LOOKAHEAD and (self.seg_ticks%scan_freq == 0 or self.seg_brake_dist == 0.0):
                    self.seg_brake_dist = self.get_braking_distance(track,self.speed,gear,rpm,self.seg_target_speed,use_perceived=True)
                    if self.seg_weather_mismatch > 0.0:
                        self.seg_brake_dist = round(self.seg_brake_dist*(1.0+(self.seg_weather_mismatch*CAL.MISMATCH.BRAKE_MARGIN)),1)
                if rem_dist <= self.seg_brake_dist and self.speed > self.seg_target_speed:
                    throttle,brake = 0.0,1.0
                elif self.speed < CAL.MISTAKE.MIN_RECOVERY_SPEED:
                    if self.seg_offtrack:
                        throttle,brake = CAL.PIT.LIMITER_CRUISE,0.0
                    else:
                        self.driver.active_mistake_timer = 0.0
                        throttle,brake = self.get_throttle_limit(track,self.speed,gear,rpm,use_perceived=True),0.0
                else:
                    throttle = 0.0
                    brake = CAL.MISTAKE.OFFTRACK_BRAKE_DRAG if self.seg_offtrack else 0.0
            elif distance_in_corner < self.seg_apex_dist:
                if self.speed > self.seg_target_speed and rem_dist <= CAL.SIM.CORNER_LOOKAHEAD and (self.seg_ticks%scan_freq == 0 or self.seg_brake_dist == 0.0):
                    self.seg_brake_dist = self.get_braking_distance(track,self.speed,gear,rpm,self.seg_target_speed,use_perceived=use_perc)
                    if self.seg_weather_mismatch > 0.0:
                        self.seg_brake_dist = round(self.seg_brake_dist*(1.0+(self.seg_weather_mismatch*CAL.MISMATCH.BRAKE_MARGIN)),1)
                if rem_dist <= self.seg_brake_dist and self.speed > self.seg_target_speed:
                    throttle,brake = 0.0,1.0
                else:
                    progress = distance_in_corner/max(self.seg_apex_dist,PHY.MIN_VELOCITY_SENSE)
                    error = self.seg_target_corner_speed-self.speed
                    if error > 0:
                        throttle = min(max(error*self.driver.val_entry_aggression,0.0),self.get_throttle_limit(track,self.speed,gear,rpm,use_perceived=use_perc))
                        brake = 0.0
                    else:
                        throttle = 0.0
                        excess_speed = -error
                        if excess_speed < self.driver.val_entry_tolerance:
                            brake = 0.0
                        else:
                            trail_limit = max(0.0,CAL.DRIVER.TRAIL_BRAKE_MAX*(1.0-(progress**CAL.DRIVER.TRAIL_BRAKE_EXP)))
                            brake_demand = (excess_speed-self.driver.val_entry_tolerance)*self.driver.val_braking_aggression
                            brake = min(max(brake_demand,0.0),trail_limit)
            else:
                progress = (distance_in_corner-self.seg_apex_dist)/(self.seg_length-self.seg_apex_dist)
                exit_target_speed = self.seg_target_corner_speed*(1.0+(self.driver.val_exit_aggression*progress))
                if self.speed > self.seg_target_speed and rem_dist <= CAL.SIM.CORNER_LOOKAHEAD and (self.seg_ticks%scan_freq == 0 or self.seg_brake_dist == 0.0):
                    self.seg_brake_dist = self.get_braking_distance(track,self.speed,gear,rpm,self.seg_target_speed,use_perceived=use_perc)
                    if self.seg_weather_mismatch > 0.0:
                        self.seg_brake_dist = round(self.seg_brake_dist*(1.0+(self.seg_weather_mismatch*CAL.MISMATCH.BRAKE_MARGIN)),1)
                    if not is_cal and self.current_lap >= CAL.FUEL.LICO_MIN_LAP and mode != "Qualifying":
                        lap_d = getattr(self,"calibrated_lap_dist",self.lap_length_m)
                        current_overall_dist = max(1.0,((self.current_lap-1)*lap_d)+max(0.0,self.current_lap_dist))
                        rem_overall_dist = max(1.0,self.total_race_dist-current_overall_dist)
                        consumed_fuel = self.starting_fuel-self.tank.current_volume
                        proj_req = (consumed_fuel/current_overall_dist)*rem_overall_dist
                        avail_fuel = max(0.0,self.tank.current_volume-CAL.FUEL.RESERVE_BUFFER)
                        if proj_req > avail_fuel:
                            severity = min(1.0,((proj_req-avail_fuel)/max(PHY.MIN_VELOCITY_SENSE,avail_fuel))*CAL.FUEL.LICO_SEV_MULT)
                            self.seg_coast_dist = (self.speed/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER)*CAL.FUEL.LICO_TIME_MULT*severity
                        else:
                            self.seg_coast_dist = 0.0
                if rem_dist <= self.seg_brake_dist and self.speed > self.seg_target_speed:
                    throttle,brake = 0.0,1.0
                elif rem_dist <= (self.seg_brake_dist+self.seg_coast_dist) and self.speed > self.seg_target_speed:
                    throttle,brake = 0.0,0.0
                else:
                    error = exit_target_speed-self.speed
                    if error > 0:
                        perc_t_lim = self.get_throttle_limit(track,self.speed,gear,rpm,use_perceived=use_perc)
                        throttle = min(max(error*self.driver.val_throttle_aggression,0.0),perc_t_lim)
                        brake = 0.0
                        if not is_cal and not self.seg_exit_snap_checked:
                            real_t_lim = self.get_throttle_limit(track,self.speed,gear,rpm,use_perceived=False)
                            if real_t_lim < CAL.MISTAKE.OS_TRACTION_CEIL and throttle >= (real_t_lim*CAL.MISTAKE.OS_THROTTLE_RATIO):
                                self.seg_exit_snap_checked = True
                                excess_throttle = max(0.0,throttle-real_t_lim)
                                cold_bonus = CAL.MISTAKE.OS_COLD_BONUS if self.tire.temp_state == "Cold" else 0.0
                                oversteer_shock = self.driver.get_oversteer_shock(self.handling_balance)
                                snap_prob = (((excess_throttle*CAL.MISTAKE.OS_EXCESS_W)+(CAL.MISTAKE.OS_BASE_PROB*(1.0+((1.0-self.driver.val_consistency)*CAL.MISTAKE.OS_CONS_W)+(self.driver.val_aggression*CAL.MISTAKE.OS_AGG_W)+(self.driver.fatigue*CAL.MISTAKE.OS_FAT_W)))+cold_bonus)*(1.0+(oversteer_shock*CAL.DRIVER.BAL_OVERSTEER_SCALE)))*CAL.MISTAKE.OS_CAL_SCALE*CAL.MODE.RISK[self.chassis_mode]
                                if excess_throttle >= CAL.MISTAKE.OS_FORCE_EXCESS or random.random() < snap_prob:
                                    self.driver.active_mistake_timer = round(random.uniform(CAL.MISTAKE.OS_DUR_RANGE[0],CAL.MISTAKE.OS_DUR_RANGE[1]),2)
                                    self.seg_offtrack = False
                                    throttle = 0.0
                                    self.seg_extra_wear += CAL.MISTAKE.OS_WEAR
                                    self.seg_extra_heat += CAL.MISTAKE.OS_HEAT
                                    self.driver.lap_mistakes += 1
                                    self.driver.incidents["l3"] += 1
                                    self.driver.update_confidence(-CAL.DRIVER.CONF_OVERSTEER_DROP)
                                    events.append(("incident","oversteer",f"❓ Lap {int(self.current_lap):02d} | {self.driver.name} {self.driver.number} ({self.constructor}) | Exit Oversteer Snap Out Of {self.seg_name}"))
                    else:
                        throttle,brake = 0.0,0.0
        if not is_cal:
            if self.wheelspin_timer > 0.0:
                self.wheelspin_timer = max(0.0,self.wheelspin_timer-DT)
                throttle *= CAL.RACE.LAUNCH_WHEELSPIN_THROTTLE
            if self.battle_timer > 0.0:
                throttle *= self.battle_mult
            if self.blue_flag_timer > 0.0:
                throttle *= CAL.RACE.BLUE_FLAG_YIELD_MULT
            if speed_cap is not None and not self.seg_is_pit:
                if self.speed > speed_cap+CAL.RACE.SPEED_CAP_HARD_DV:
                    throttle = 0.0
                    brake = max(brake,CAL.RACE.SPEED_CAP_HARD_BRAKE)
                elif self.speed > speed_cap+CAL.RACE.SPEED_CAP_SOFT_DV:
                    throttle = 0.0
                    brake = max(brake,CAL.RACE.SPEED_CAP_SOFT_BRAKE)
                elif self.speed > speed_cap-CAL.RACE.SPEED_CAP_SOFT_DV:
                    throttle = min(throttle,CAL.RACE.SPEED_CAP_CRUISE_THROTTLE)
        prev_dist = self.current_lap_dist
        thrust = self.get_thrust(self.speed,gear,rpm)*throttle
        acc = self.estimate_RK2(track,gear,rpm,throttle,brake)
        if not is_cal and self.seg_offtrack and self.driver.active_mistake_timer > 0.0:
            self.current_lap_dist = prev_dist+((self.current_lap_dist-prev_dist)*CAL.MISTAKE.OFFTRACK_PATH_MULT)
        consume = self.consume_fuel(rpm,throttle)
        if is_cal:
            self.seg_ticks += 1
            if (self.current_lap_dist-self.seg_start_dist) >= self.seg_length:
                return [("seg_done",)]
            return events
        self.total_dist += (self.current_lap_dist-prev_dist)
        self.race_time += DT
        self.top_speed = max(self.top_speed,int(self.speed))
        wear = self.wear_tires(track,self.speed,gear,rpm,throttle,brake,is_corner=(self.seg_type == "Corner"),acc=acc,extra_wear=self.seg_extra_wear,extra_heat=self.seg_extra_heat,is_offtrack=self.seg_offtrack)
        self.seg_extra_wear = 0.0
        self.seg_extra_heat = 0.0
        self.wear_mechanics(track,self.speed,gear,rpm,throttle,brake)
        if self.status != "Running":
            events.append(("dnf","mech",self.status))
            return events
        if self.seg_ticks%log_freq == 0:
            if self.enable_telemetry:
                self.record_telemetry(track,self.seg_name,gear,rpm,throttle,brake,acc,consume,wear,thrust,self.seg_radius)
            else:
                long_g = acc/PHY.GF
                lat_g = min(CAL.SIM.MAX_FAST_LAT_G,((self.speed/PHY.FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER)**2/self.seg_radius)/PHY.GF) if self.seg_radius > CAL.SIM.MIN_CORNER_RADIUS else 0.0
                neck_g = math.sqrt((long_g**2)+(lat_g**2))
                self.driver.update_fatigue(neck_g,1.0,(1.0/CAL.SIM.LOG_FREQ)*CAL.MODE.FATIGUE[self.chassis_mode])
        self.seg_ticks += 1
        if (self.current_lap_dist-self.seg_start_dist) >= self.seg_length:
            if self.seg_is_pit:
                busy_until,no_spare_dnf = self.start_realtime_pit_box(track,team_pit_busy_until=team_pit_busy_until)
                if no_spare_dnf:
                    events.append(("dnf","wing",self.status))
                    return events
                events.append(("pit_box_enter",busy_until))
                return events
            next_idx = self.seg_idx+1
            if next_idx < len(self.track_segments):
                events.extend(self.prepare_segment(track,next_idx,mode,laps,sc_active=sc_active))
            else:
                lap_raw = self.current_lap_time+(random.choice([0,1,2,3,4,5,6,7,8,9])/1000.0)
                self.laps_completed += 1
                self.lap_times_map[self.current_lap] = self.format_time(lap_raw)
                if not self.driver.lap_offtrack and (self.best_lap_raw is None or lap_raw < self.best_lap_raw):
                    self.best_lap_raw = lap_raw
                    self.best_lap_num = self.current_lap
                    self.best_compound = self.tire.spec
                if not self.lap_pitted and self.tire.spec == self.lap_start_spec and self.driver.lap_mistakes == 0:
                    lap_wear_delta = max(CAL.STRATEGY.MIN_WEAR_SAMPLE,(self.tire.wear*CAL.TIRE.WEAR_MULT)-self.lap_start_wear)
                    self.compound_wear_samples[self.tire.spec].append(lap_wear_delta)
                    self.clean_lap_times.append(self.current_lap_time)
                self.driver.apply_lap_confidence()
                events.append(("lap_done",self.current_lap,lap_raw))
                if self.current_lap >= laps or finish_after_lap:
                    self.finished = True
                    self.finish_time = self.race_time
                    return events
                self.current_lap += 1
                self.current_lap_dist = 0.0
                self.current_lap_time = 0.0
                self.driver.lap_mistakes = 0
                self.driver.lap_minor_mistakes = 0
                self.driver.lap_offtrack = False
                if self.weather_seq[self.current_lap-1] != self.weather_seq[self.current_lap-2]:
                    real_mu_now = self.get_effective_friction_coeff(use_perceived=False)
                    if real_mu_now < self.driver.perceived_mu:
                        vis_snap = CAL.MISMATCH.VISUAL_SNAP_BASE+(self.driver.val_adapt_norm*CAL.MISMATCH.VISUAL_SNAP_ADAPT)
                        self.driver.perceived_mu = round((self.driver.perceived_mu*(1.0-vis_snap))+(real_mu_now*vis_snap),3)
                self.pit_call,planned = self.evaluate_pit_strategy(track,mode,laps)
                cur_wear = self.tire.wear*CAL.TIRE.WEAR_MULT
                rem_sc_laps = laps-self.current_lap
                w_now = self.weather_seq[self.current_lap-1]
                dry_thresh = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/CAL.WEATHER.DRY_THRESH_DIV
                wet_thresh = (CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_EXTREME_WET)/2.0
                wpl_map = self.get_live_wear_rates(track)
                owes_hard_sc = (not self.wet_session_triggered) and ("Hard" not in self.used_dry_compounds) and (w_now < dry_thresh)
                sc_free_hard_stop = owes_hard_sc and (self.current_lap >= max(8,int(laps*0.25))) and ((rem_sc_laps*wpl_map["Hard"]) <= CAL.STRATEGY.FINISH_MAX_WEAR)
                if not self.pit_call and sc_active and mode == "Race" and rem_sc_laps >= CAL.RACE.SC_PIT_MIN_REM_LAPS and (cur_wear >= CAL.RACE.SC_PIT_MIN_WEAR or sc_free_hard_stop):
                    if w_now < dry_thresh:
                        if owes_hard_sc or ((rem_sc_laps*wpl_map["Soft"]) > CAL.STRATEGY.FINISH_MAX_WEAR):
                            planned = "Hard"
                        else:
                            planned = "Soft"
                    elif w_now < wet_thresh:
                        planned = "Intermediate"
                    else:
                        planned = "Wet"
                    self.pit_call = True
                if self.pit_call:
                    resolved,is_used = self.pick_available_compound(planned,allow_used=(mode == "Race"))
                    if resolved is None:
                        if mode == "Race":
                            self.status = f"❌ Lap {int(self.current_lap):02d} | {self.driver.name!s} {self.driver.number!s} ({self.constructor!s}) | DNF: Out Of Usable Tires"
                            events.append(("dnf","tires",self.status))
                        else:
                            self.status = "Finished (Allocation Spent)"
                            self.pit_call = False
                            self.planned_pit_compound = None
                            events.append(("alloc_spent",f"📡 Lap {int(self.current_lap):02d} | {self.driver.name} {self.driver.number} ({self.constructor}) | Pitwall: Allocation spent, box to end session."))
                        return events
                    resolved_spec = resolved.spec if is_used else resolved
                    resolved_wear = (resolved.wear*CAL.TIRE.WEAR_MULT) if is_used else 0.0
                    needs_wing = self.chassis.front_wing_health <= CAL.PIT.FW_PIT_THRESH
                    pointless_same = (
                        not needs_wing
                        and resolved_spec == self.tire.spec
                        and (
                            (resolved_spec != planned and cur_wear < CAL.STRATEGY.MAX_SAFE_WEAR)
                            or cur_wear < CAL.RACE.SC_PIT_MIN_WEAR
                            or (is_used and resolved_wear >= cur_wear-0.10)
                        )
                    )
                    if pointless_same:
                        self.pit_call = False
                        self.planned_pit_compound = None
                        self.planned_pit_is_used = False
                    else:
                        self.planned_pit_compound = resolved
                        self.planned_pit_is_used = is_used
                self.lap_pitted = self.pit_call
                self.lap_start_spec = self.tire.spec
                self.lap_start_wear = self.tire.wear*CAL.TIRE.WEAR_MULT
                events.extend(self.prepare_segment(track,0,mode,laps,sc_active=sc_active))
        return events
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
def load_grid(filename="ERA.json"):
    filepath = os.path.join(BASE_DIR,filename)
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Era grid file not found: {filepath}")
    with open(filepath,"r",encoding="utf-8") as f:
        data = json.load(f)
    drivers = {
        did: Driver(d["name"],d["weight"],d["nation"],d["number"],**d["stats"],**d["style"])
        for did,d in data["drivers"].items()
    }
    crews = {}
    for cid,c in data["crews"].items():
        tp,ce,ca,sd = c["team_principal"],c["chief_engineer"],c["chief_aerodynamicist"],c["sporting_director"]
        crews[cid] = Crew(
            c["brand"],c["name"],c["status"],
            tp["name"],tp["nation"],tp["leadership"],tp["political_clout"],tp["financial_acumen"],tp["crisis_management"],
            ce["name"],ce["nation"],ce["mechanical_ingenuity"],ce["reliability_focus"],ce["chassis_rigidity"],ce["resource_allocation"],
            ca["name"],ca["nation"],ca["wind_tunnel_mastery"],ca["drag_reduction"],ca["ground_effect_tuning"],ca["cooling_integration"],
            sd["name"],sd["nation"],sd["pit_crew_discipline"],sd["session_strategy"]
        )
    brakes = {
        bid: Brakes(crews[b["crew"]].name,b["material"],REG.BRAKE.MASS,REG.BRAKE.RADIUS,REG.BRAKE.AREA,REG.BRAKE.BASE_PRESSURE_RATIO,b["front_bias"],b["friction_coeff"],b["cooling_eff"],REG.BRAKE.STEEL_SPECIFIC_HEAT,b["reliability"])
        for bid,b in data["brakes"].items()
    }
    transmissions = {
        tid: Transmission(crews[t["crew"]].name,t["structure"],t["alignment"],REG.TRANS.GEAR_COUNT,t["mass"],t["mech_eff"],t["reliability"])
        for tid,t in data["transmissions"].items()
    }
    engines = {
        eid: Engine(crews[e["crew"]].name,e["config"],REG.ENGINE.DISPLACEMENT,e["bank_angle"],e["mass"],e["torque"],REG.ENGINE.MAX_RPM,REG.ENGINE.IDLE_RPM,e["mech_eff"],REG.ENGINE.THERMAL_EFF,e["reliability"])
        for eid,e in data["engines"].items()
    }
    chassis = {
        chid: Chassis(crews[ch["crew"]].name,ch["mass"],ch["weight_dist_front"],ch["wheelbase"],ch["length"],ch["width"],ch["track_width"],ch["track_height"],ch["front_wing"],ch["rear_wing"],ch["chassis"],ch["bodywork"],ch["skirts"],ch["venturi"],ch["reliability"])
        for chid,ch in data["chassis"].items()
    }
    return [
        Car(crews[e["crew"]].name,crews[e["crew"]],drivers[e["driver"]],chassis[e["chassis"]],TANK,engines[e["engine"]],transmissions[e["transmission"]],brakes[e["brakes"]],C1,WEATHER)
        for e in data["entries"]
    ]
ENTRY_LIST = load_grid()
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
def SCRUTINEERING(LIST,ACTIVE_WORKS=None):
    CLEARED_ENTRY = []
    TEAM_GROUPS = {}
    for CAR in LIST:
        TEAM_GROUPS.setdefault(CAR.constructor,[]).append(CAR)
    if ACTIVE_WORKS is not None:
        WORKS_ENGINES = set(ACTIVE_WORKS)
    elif len(TEAM_GROUPS) > 1:
        WORKS_ENGINES = {c.chassis.constructor for c in LIST if c.engine.constructor == c.chassis.constructor}
    else:
        WORKS_ENGINES = None
    for CAR in LIST:
        INFRACTIONS = []
        if not (REG.CHASSIS.MIN_SETUP <= CAR.drag_setup <= REG.CHASSIS.MAX_SETUP): INFRACTIONS.append(f"Illegal Drag Setup: {CAR.drag_setup}")
        if not (REG.CHASSIS.MIN_SETUP <= CAR.downforce_setup <= REG.CHASSIS.MAX_SETUP): INFRACTIONS.append(f"Illegal Downforce Setup: {CAR.downforce_setup}")
        if not (REG.BRAKE.FRONT_BIAS_RANGE[0] <= CAR.brakes.front_bias <= REG.BRAKE.FRONT_BIAS_RANGE[1]): INFRACTIONS.append(f"Illegal Brake Front Bias: {CAR.brakes.front_bias}")
        if not (REG.BRAKE.FRICTION_RANGE[0] <= CAR.brakes.friction_coeff <= REG.BRAKE.FRICTION_RANGE[1]): INFRACTIONS.append(f"Illegal Brake Friction Coeff: {CAR.brakes.friction_coeff}")
        if not (REG.BRAKE.COOLING_RANGE[0] <= CAR.brakes.cooling_eff <= REG.BRAKE.COOLING_RANGE[1]): INFRACTIONS.append(f"Illegal Brake Cooling Eff: {CAR.brakes.cooling_eff}")
        if not (REG.BRAKE.RELIABILITY_RANGE[0] <= CAR.brakes.reliability <= REG.BRAKE.RELIABILITY_RANGE[1]): INFRACTIONS.append(f"Illegal Brake Reliability: {CAR.brakes.reliability}")
        if not (REG.TRANS.MASS_RANGE[0] <= CAR.transmission.mass <= REG.TRANS.MASS_RANGE[1]): INFRACTIONS.append(f"Illegal Transmission Mass: {CAR.transmission.mass}")
        if not (REG.TRANS.MECH_EFF_RANGE[0] <= CAR.transmission.mech_eff <= REG.TRANS.MECH_EFF_RANGE[1]): INFRACTIONS.append(f"Illegal Transmission Mech Eff: {CAR.transmission.mech_eff}")
        if not (REG.TRANS.RELIABILITY_RANGE[0] <= CAR.transmission.reliability <= REG.TRANS.RELIABILITY_RANGE[1]): INFRACTIONS.append(f"Illegal Transmission Reliability: {CAR.transmission.reliability}")
        if not (REG.ENGINE.MASS_RANGE[0] <= CAR.engine.mass <= REG.ENGINE.MASS_RANGE[1]): INFRACTIONS.append(f"Illegal Engine Mass: {CAR.engine.mass}")
        if not (REG.ENGINE.MECH_EFF_RANGE[0] <= CAR.engine.mech_eff <= REG.ENGINE.MECH_EFF_RANGE[1]): INFRACTIONS.append(f"Illegal Engine Mech Eff: {CAR.engine.mech_eff}")
        if not (REG.ENGINE.RELIABILITY_RANGE[0] <= CAR.engine.reliability <= REG.ENGINE.RELIABILITY_RANGE[1]): INFRACTIONS.append(f"Illegal Engine Reliability: {CAR.engine.reliability}")
        if not (REG.PERSONNEL.DRIVER_RATING_RANGE[0] <= CAR.driver.pace <= REG.PERSONNEL.DRIVER_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Driver Pace Rating: {CAR.driver.pace}")
        if not (REG.PERSONNEL.DRIVER_RATING_RANGE[0] <= CAR.driver.attack <= REG.PERSONNEL.DRIVER_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Driver Attack Rating: {CAR.driver.attack}")
        if not (REG.PERSONNEL.DRIVER_RATING_RANGE[0] <= CAR.driver.defence <= REG.PERSONNEL.DRIVER_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Driver Defence Rating: {CAR.driver.defence}")
        if not (REG.PERSONNEL.DRIVER_RATING_RANGE[0] <= CAR.driver.consistency <= REG.PERSONNEL.DRIVER_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Driver Consistency Rating: {CAR.driver.consistency}")
        if not (REG.PERSONNEL.DRIVER_RATING_RANGE[0] <= CAR.driver.aggression <= REG.PERSONNEL.DRIVER_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Driver Aggression Rating: {CAR.driver.aggression}")
        if not (REG.PERSONNEL.DRIVER_RATING_RANGE[0] <= CAR.driver.stamina <= REG.PERSONNEL.DRIVER_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Driver Stamina Rating: {CAR.driver.stamina}")
        if not (REG.PERSONNEL.DRIVER_RATING_RANGE[0] <= CAR.driver.adaptability <= REG.PERSONNEL.DRIVER_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Driver Adaptability Rating: {CAR.driver.adaptability}")
        if not (REG.PERSONNEL.DRIVER_RATING_RANGE[0] <= CAR.driver.wet <= REG.PERSONNEL.DRIVER_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Driver Wet Rating: {CAR.driver.wet}")
        if not (REG.PERSONNEL.CREW_RATING_RANGE[0] <= CAR.crew.chief_engineer_mechanical_ingenuity <= REG.PERSONNEL.CREW_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal CE Mechanical Rating: {CAR.crew.chief_engineer_mechanical_ingenuity}")
        if not (REG.PERSONNEL.CREW_RATING_RANGE[0] <= CAR.crew.chief_engineer_resource_allocation <= REG.PERSONNEL.CREW_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal CE Resource Rating: {CAR.crew.chief_engineer_resource_allocation}")
        if not (REG.PERSONNEL.CREW_RATING_RANGE[0] <= CAR.crew.chief_aerodynamicist_wind_tunnel_mastery <= REG.PERSONNEL.CREW_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal CA Wind Tunnel Rating: {CAR.crew.chief_aerodynamicist_wind_tunnel_mastery}")
        if not (REG.PERSONNEL.CREW_RATING_RANGE[0] <= CAR.crew.chief_aerodynamicist_drag_reduction <= REG.PERSONNEL.CREW_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal CA Drag Rating: {CAR.crew.chief_aerodynamicist_drag_reduction}")
        if not (REG.PERSONNEL.CREW_RATING_RANGE[0] <= CAR.crew.chief_aerodynamicist_ground_effect_tuning <= REG.PERSONNEL.CREW_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal CA Ground Effect Rating: {CAR.crew.chief_aerodynamicist_ground_effect_tuning}")
        if not (REG.PERSONNEL.CREW_RATING_RANGE[0] <= CAR.crew.sporting_director_pit_crew_discipline <= REG.PERSONNEL.CREW_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal SD Pit Crew Rating: {CAR.crew.sporting_director_pit_crew_discipline}")
        if not (REG.PERSONNEL.CREW_RATING_RANGE[0] <= CAR.crew.sporting_director_session_strategy <= REG.PERSONNEL.CREW_RATING_RANGE[1]): INFRACTIONS.append(f"Illegal SD Strategy Rating: {CAR.crew.sporting_director_session_strategy}")
        if not (REG.CHASSIS.MASS_RANGE[0] <= CAR.chassis.mass <= REG.CHASSIS.MASS_RANGE[1]): INFRACTIONS.append(f"Illegal Chassis Mass: {CAR.chassis.mass}")
        if not (REG.CHASSIS.WDF_RANGE[0] <= CAR.chassis.weight_dist_front <= REG.CHASSIS.WDF_RANGE[1]): INFRACTIONS.append(f"Illegal Front Weight Dist: {CAR.chassis.weight_dist_front}")
        if not (REG.CHASSIS.WHEELBASE_RANGE[0] <= CAR.chassis.wheelbase <= REG.CHASSIS.WHEELBASE_RANGE[1]): INFRACTIONS.append(f"Illegal Wheelbase: {CAR.chassis.wheelbase}")
        if not (REG.CHASSIS.LENGTH_RANGE[0] <= CAR.chassis.length <= REG.CHASSIS.LENGTH_RANGE[1]): INFRACTIONS.append(f"Illegal Car Length: {CAR.chassis.length}")
        if not (REG.CHASSIS.WIDTH_RANGE[0] <= CAR.chassis.width <= REG.CHASSIS.WIDTH_RANGE[1]): INFRACTIONS.append(f"Illegal Car Width: {CAR.chassis.width}")
        if not (REG.CHASSIS.TRACK_WIDTH_RANGE[0] <= CAR.chassis.track_width <= REG.CHASSIS.TRACK_WIDTH_RANGE[1]): INFRACTIONS.append(f"Illegal Track Width: {CAR.chassis.track_width}")
        if not (REG.CHASSIS.TRACK_HEIGHT_RANGE[0] <= CAR.chassis.track_height <= REG.CHASSIS.TRACK_HEIGHT_RANGE[1]): INFRACTIONS.append(f"Illegal Track Height: {CAR.chassis.track_height}")
        if not (REG.CHASSIS.FRH_RANGE[0] <= CAR.chassis.ride_height_front <= REG.CHASSIS.FRH_RANGE[1]): INFRACTIONS.append(f"Illegal Front Ride Height: {CAR.chassis.ride_height_front}")
        if not (REG.CHASSIS.RRH_RANGE[0] <= CAR.chassis.ride_height_rear <= REG.CHASSIS.RRH_RANGE[1]): INFRACTIONS.append(f"Illegal Rear Ride Height: {CAR.chassis.ride_height_rear}")
        if not (REG.CHASSIS.SPRING_RANGE[0] <= CAR.chassis.spring_coeff <= REG.CHASSIS.SPRING_RANGE[1]): INFRACTIONS.append(f"Illegal Spring Coeff: {CAR.chassis.spring_coeff}")
        if not (REG.CHASSIS.RATING_RANGE[0] <= CAR.chassis.val_fw <= REG.CHASSIS.RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Front Wing Rating: {CAR.chassis.val_fw}")
        if not (REG.CHASSIS.RATING_RANGE[0] <= CAR.chassis.val_rw <= REG.CHASSIS.RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Rear Wing Rating: {CAR.chassis.val_rw}")
        if not (REG.CHASSIS.RATING_RANGE[0] <= CAR.chassis.val_ch <= REG.CHASSIS.RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Chassis Rating: {CAR.chassis.val_ch}")
        if not (REG.CHASSIS.RATING_RANGE[0] <= CAR.chassis.val_bw <= REG.CHASSIS.RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Bodywork Rating: {CAR.chassis.val_bw}")
        if not (REG.CHASSIS.RATING_RANGE[0] <= CAR.chassis.val_sk <= REG.CHASSIS.RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Skirts Rating: {CAR.chassis.val_sk}")
        if not (REG.CHASSIS.RATING_RANGE[0] <= CAR.chassis.val_ve <= REG.CHASSIS.RATING_RANGE[1]): INFRACTIONS.append(f"Illegal Venturi Rating: {CAR.chassis.val_ve}")
        if not (REG.CHASSIS.RELIABILITY_RANGE[0] <= CAR.chassis.reliability <= REG.CHASSIS.RELIABILITY_RANGE[1]): INFRACTIONS.append(f"Illegal Chassis Reliability: {CAR.chassis.reliability}")
        if not (REG.CHASSIS.MIN_DRY_WEIGHT <= CAR.dry_mass <= REG.CHASSIS.MAX_DRY_WEIGHT): INFRACTIONS.append(f"Illegal Dry Car Mass: {CAR.dry_mass}")
        if CAR.tank.constructor != REG.FUEL.TANK_SUPPLIER: INFRACTIONS.append(f"Illegal Fuel Tank Supplier: {CAR.tank.constructor}")
        if CAR.transmission.constructor not in (CAR.chassis.constructor,CAR.engine.constructor): INFRACTIONS.append(f"Illegal Transmission Supplier: {CAR.transmission.constructor}")
        if CAR.engine.constructor != CAR.chassis.constructor and WORKS_ENGINES is not None and CAR.engine.constructor not in WORKS_ENGINES: INFRACTIONS.append(f"Illegal Engine Supplier: {CAR.engine.constructor} Does Not Compete As A Works Team In FWC")
        if CAR.engine.bank_angle not in REG.ENGINE.BANK_ANGLE_OPTIONS: INFRACTIONS.append(f"Illegal Engine Bank Angle: {CAR.engine.bank_angle}")
        if CAR.engine.torque > REG.ENGINE.MAX_TORQUE: INFRACTIONS.append(f"Illegal Engine Torque: {CAR.engine.torque}")
        if CAR.driver.weight < REG.PERSONNEL.COCKPIT_MASS: INFRACTIONS.append(f"Illegal Driver Mass: {CAR.driver.weight}")
        if CAR.driver.balance_pref not in REG.PERSONNEL.BALANCE_PREF_OPTIONS: INFRACTIONS.append(f"Illegal Driver Balance Pref: {CAR.driver.balance_pref}")
        if len(INFRACTIONS) == 0:
            print(f"📡 {CAR.driver.name} {CAR.driver.number} ({CAR.constructor}) ✅ Pitwall: Scrutineering cleared, mate. Car is legal and sealed—you're good to roll out.")
            CLEARED_ENTRY.append(CAR)
        else:
            print(f"📡 {CAR.driver.name} {CAR.driver.number} ({CAR.constructor}) ❌ Pitwall: Kill the engine, shut it down. Stewards failed the car at scrutineering—we're disqualified from the session.")
            for INF in INFRACTIONS: print(f"📡 {CAR.driver.name} {CAR.driver.number} ({CAR.constructor}) ❌ Pitwall: {INF}")
    return CLEARED_ENTRY
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
def format_session_time(raw_time):
    total_ms = round(raw_time*1000)
    hours = total_ms//3600000
    minutes = (total_ms%3600000)//60000
    seconds = (total_ms%60000)//1000
    milliseconds = total_ms%1000
    if hours > 0:
        return f"{hours}:{minutes:02d}:{seconds:02d}.{milliseconds:03d}"
    return f"{minutes}:{seconds:02d}.{milliseconds:03d}"
def print_leaderboard(title,results):
    ordered = sorted(results,key=lambda r:(r["best_lap_raw"] is None,r["best_lap_raw"] if r["best_lap_raw"] is not None else 1e9))
    leader_time = ordered[0]["best_lap_raw"] if len(ordered) > 0 else None
    w = 143
    bar = "═"*w
    sub = "─"*w
    print(f"\n{bar}")
    print(f"🏆 {title}")
    print(sub)
    print(f"{'Pos.':<4} {'No.':<4} {'Driver':<40} {'Constructor':<40} {'Best':<11} {'Gap':<9} {'Int.':<9} {'Tire':<7} {'Set':<7} {'Laps':<7} {'Top':<7} {'Status'}")
    print(sub)
    prev_time = None
    for idx,r in enumerate(ordered,1):
        bt = r["best_lap_raw"]
        if bt is None:
            best_str,gap_str,int_str = "No Time","-","-"
        else:
            best_str = format_session_time(bt)
            gap_str = "Leader" if idx == 1 else f"+{bt-leader_time:.3f}s"
            int_str = "-" if (idx == 1 or prev_time is None) else f"+{bt-prev_time:.3f}s"
        cmp_str = r["best_compound"][:5] if r["best_compound"] else "-"
        set_str = r.get("best_set") or "-"
        top_str = f"{int(r['top_speed']):03d}" if r["top_speed"] > 0 else "-"
        print(f"P{idx:02d}  {r['number']:<4} {r['driver']:<40} {r['constructor']:<40} {best_str:<11} {gap_str:<9} {int_str:<9} {cmp_str:<7} {set_str:<7} {r['laps']:<7} {top_str:<7} {r['status']}")
        if bt is not None:
            prev_time = bt
    print(bar)
    return ordered
def print_circuit_info():
    w = 140
    bar = "═"*w
    sub = "─"*w
    print(f"\n{bar}")
    print("📅 Formula World Challenge | Circuit Info")
    print(sub)
    print(
        f"{'Rnd':<5}{'Code':<6}{'Grand Prix':<28}{'Circuit':<36}{'Country':<16}"
        f"{'Len.':<8}{'Laps':<6}{'Turns':<7}{'Aero':<8}{'Abras.':<8}{'Heat':<8}{'Rain'}"
    )
    print(sub)
    for rnd,(code,t) in enumerate(CIRCUITS.items(),1):
        aero_str = f"{t.aero_index:+.2f}"
        abras_str = f"{t.abrasiveness:+.2f}"
        heat_str = f"{t.heat_index:+.2f}"
        rain_str = f"%{round(t.rain_prob*100)}"
        print(
            f"R{rnd:02d}  {code:<6}{t.title:<28}{t.GP:<36}{t.country:<16}"
            f"{t.theoretical_length:<8.3f}{t.target_lap:<6}{t.turns:<7}{aero_str:<8}{abras_str:<8}{heat_str:<8}{rain_str}"
        )
    print(bar)
def print_grid_info(entry_list):
    rows = [(car.driver,car.constructor) for car in entry_list]
    rows.sort(key=lambda r:(-r[0].pace,-r[0].wet))
    w = 176
    bar = "═"*w
    sub = "─"*w
    print(f"\n{bar}")
    print("🏎️  Formula World Challenge | Grid Info")
    print(sub)
    print(
        f"{'Rank':<6}{'No.':<5}{'Driver':<24}{'Ntl.':<5}"
        f"{'Pace':<6}{'Attack':<8}{'Defence':<9}{'Consistency':<13}{'Aggression':<12}{'Stamina':<9}{'Adaptability':<14}{'Wet':<5}"
        f"{'Shift':<15}{'Smooth':<10}{'Balance':<12}{'Constructor'}"
    )
    print(sub)
    for idx,(d,team) in enumerate(rows,1):
        print(
            f"#{idx:02d}   {d.number:<5}{d.name:<24}{d.nation:<5}"
            f"{d.pace:<6}{d.attack:<8}{d.defence:<9}{d.consistency:<13}{d.aggression:<12}{d.stamina:<9}{d.adaptability:<14}{d.wet:<5}"
            f"{d.shifting:<15}{d.smoothness:<10}{d.balance_pref:<12}{team}"
        )
    print(bar)
def print_competition_info(entry_list):
    def norm(val,lo,hi):
        return max(0.0,min(1.0,(val-lo)/(hi-lo)))
    r_lo,r_hi = REG.CHASSIS.RATING_RANGE
    r_span = r_hi-r_lo
    pt_max_m = REG.ENGINE.MASS_RANGE[1]+REG.TRANS.MASS_RANGE[1]
    pt_span_m = pt_max_m-(REG.ENGINE.MASS_RANGE[0]+REG.TRANS.MASS_RANGE[0])
    team_groups = {}
    for car in entry_list:
        team_groups.setdefault(car.constructor,[]).append(car)
    rows = []
    for team_name,team_cars in team_groups.items():
        c0 = team_cars[0]
        ch,eng,tr,br,cr = c0.chassis,c0.engine,c0.transmission,c0.brakes,c0.crew
        aero = round(0.17*ch.val_fw+0.17*ch.val_rw+0.17*ch.val_bw+0.233*ch.val_sk+0.257*ch.val_ve)
        mass_score = r_lo+r_span*norm(REG.CHASSIS.MASS_RANGE[1]-ch.mass,0.0,REG.CHASSIS.MASS_RANGE[1]-REG.CHASSIS.MASS_RANGE[0])
        chassis = round(0.67*ch.val_ch+0.33*mass_score)
        eff_tq = eng.torque*eng.mech_eff*tr.mech_eff
        pt_perf = r_lo+r_span*norm(eff_tq,289.0,367.0)
        pt_mass = r_lo+r_span*norm(pt_max_m-(eng.mass+tr.mass),0.0,pt_span_m)
        power = round(0.76*pt_perf+0.24*pt_mass)
        br_mu = r_lo+r_span*norm(br.friction_coeff,REG.BRAKE.FRICTION_RANGE[0],REG.BRAKE.FRICTION_RANGE[1])
        br_co = r_lo+r_span*norm(br.cooling_eff,REG.BRAKE.COOLING_RANGE[0],REG.BRAKE.COOLING_RANGE[1])
        brakes = round(0.50*br_mu+0.33*br_co+0.17*br.reliability)
        rel = round(0.30*ch.reliability+0.33*eng.reliability+0.20*tr.reliability+0.17*br.reliability)
        crew_vals = (
            cr.chief_engineer_mechanical_ingenuity,cr.chief_engineer_chassis_rigidity,cr.chief_engineer_resource_allocation,
            cr.chief_aerodynamicist_wind_tunnel_mastery,cr.chief_aerodynamicist_drag_reduction,cr.chief_aerodynamicist_ground_effect_tuning,
            cr.sporting_director_pit_crew_discipline,cr.sporting_director_session_strategy
        )
        pitwall = round(sum(crew_vals)/len(crew_vals))
        ovr = round(0.29*aero+0.23*power+0.17*chassis+0.11*rel+0.10*brakes+0.10*pitwall)
        rows.append((ovr,aero,chassis,power,brakes,rel,pitwall,team_name,eng.config))
    rows.sort(key=lambda r:(-r[0],-r[1]))
    w = 111
    bar = "═"*w
    sub = "─"*w
    print(f"\n{bar}")
    print("🏭 Formula World Challenge | Competition Info (Constructors)")
    print(sub)
    print(
        f"{'Rank':<6}{'Constructor':<26}{'Engine':<24}"
        f"{'Overall':<9}{'Aero':<6}{'Chassis':<9}{'Power':<7}{'Brakes':<8}{'Reliability':<13}{'Crew'}"
    )
    print(sub)
    for idx,(ovr,aero,chs,pwr,brk,rel,crw,name,eng_name) in enumerate(rows,1):
        print(
            f"#{idx:02d}   {name:<26}{eng_name:<24}"
            f"{ovr:<9}{aero:<6}{chs:<9}{pwr:<7}{brk:<8}{rel:<13}{crw}"
        )
    print(bar)
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
class RaceEngine:
    def __init__(self,grid_cars,track,laps=None,weather_seq=None,live_interval=1):
        self.track = track
        self.laps = laps if laps is not None else track.target_lap
        self.live_interval = live_interval
        self.session_weather = list(weather_seq) if weather_seq is not None else generate_weather_seq(track,self.laps)
        self.cars = list(grid_cars)
        self.race_clock = 0.0
        self.tick_count = 0
        self.leader_lap = 1
        self.checkered_flag = False
        self.winner_time = None
        self.team_pit_busy_until = {}
        self.blue_flag_log = {}
        self.pair_cooldowns = {}
        self.sc_active = False
        self.sc_end_lap = 0
        self.sc_count = 0
        self.speed_caps = {}
        self.track_pair_lead = {}
        self.last_tower_lap = 0
        print()
        for idx,car in enumerate(self.cars,1):
            car.init_session_state(track,"Race",self.laps,grid_pos=idx,weather_seq=self.session_weather,enable_telemetry=(TELEMETRY_OUTPUT or SAFETY_OUTPUT),reset_alloc=True,standing_start=True)
            self.speed_caps[car] = None
        ws,wmax,wmin = self.session_weather[0],max(self.session_weather),min(self.session_weather)
        if wmax-ws > (CAL.WEATHER.MEAN_WET/CAL.WEATHER.TREND_DIV):
            w_pool = weather_report_authentic_dry
        elif ws-wmin > (CAL.WEATHER.MEAN_WET/CAL.WEATHER.TREND_DIV):
            w_pool = weather_report_authentic_wet
        elif wmax < ((CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_DRY)/CAL.WEATHER.DRY_THRESH_DIV):
            w_pool = weather_report_dry
        elif wmax < ((CAL.WEATHER.MEAN_WET+CAL.WEATHER.MEAN_EXTREME_WET)/2):
            w_pool = weather_report_wet
        else:
            w_pool = weather_report_extreme_wet
        print()
        for car in self.cars:
            print(f"📡 {car.driver.name} {car.driver.number} ({car.constructor}) {random.choice(w_pool)}")
    def get_race_order(self,apply_penalties=False):
        if apply_penalties:
            finished = sorted([c for c in self.cars if c.finished],key=lambda c:(-c.laps_completed,c.finish_time+c.penalty_sec))
        else:
            finished = sorted([c for c in self.cars if c.finished],key=lambda c:(-c.laps_completed,c.finish_time))
        running = sorted([c for c in self.cars if not c.finished and c.status == "Running"],key=lambda c:-c.total_dist)
        retired = sorted([c for c in self.cars if not c.finished and c.status != "Running"],key=lambda c:-c.total_dist)
        return finished+running+retired
    def is_sc_field_bunched(self):
        lead_cars = sorted([c for c in self.cars if c.status == "Running" and not c.finished and not c.in_pit and c.pit_wait_timer <= 0.0],key=lambda c:-c.total_dist)
        if len(lead_cars) <= 1:
            return True
        leader = lead_cars[0]
        lap_len = leader.lap_length_m
        same_lap = [c for c in lead_cars if (leader.total_dist-c.total_dist) < (lap_len*CAL.RACE.SC_SAME_LAP_FRAC)]
        if len(same_lap) <= 1:
            return True
        close_count = sum(1 for i in range(1,len(same_lap)) if (same_lap[i-1].total_dist-same_lap[i].total_dist) <= CAL.RACE.SC_CLOSE_GAP_M)
        return (close_count/(len(same_lap)-1)) >= CAL.RACE.SC_BUNCHED_RATIO
    def adjudicate_stewards(self,offender,other,seg_name,is_crash_dnf,is_corner):
        if offender.status != "Running" or offender.finished:
            return
        atk_band = offender.driving_mode//100
        if is_crash_dnf:
            fault_prob = CAL.RACE.STEWARD_CRASH_FAULT_PROBS[min(max(atk_band-1,0),2)]
            if is_corner:
                fault_prob = min(CAL.RACE.STEWARD_CRASH_FAULT_MAX,fault_prob+CAL.RACE.STEWARD_CORNER_FAULT_BONUS)
            if random.random() < fault_prob:
                pen = random.choices(CAL.RACE.STEWARD_CRASH_PENS,weights=CAL.RACE.STEWARD_CRASH_PEN_WEIGHTS)[0]
                offender.penalty_sec += pen
                print(f"⚖️  Lap {int(offender.current_lap):02d} | Stewards: +{pen} s Time Penalty For {offender.driver.name} {offender.driver.number} (Causing Collision With {other.driver.name} At {seg_name})")
            else:
                print(f"⚖️  Lap {int(offender.current_lap):02d} | Stewards: No Further Action (Racing Incident — {offender.driver.name} & {other.driver.name} At {seg_name})")
        else:
            fault_prob = CAL.RACE.STEWARD_CLIP_FAULT_PROBS[0] if (is_corner or atk_band == 1) else CAL.RACE.STEWARD_CLIP_FAULT_PROBS[1]
            if random.random() < fault_prob:
                pen = random.choices(CAL.RACE.STEWARD_CLIP_PENS,weights=CAL.RACE.STEWARD_CLIP_PEN_WEIGHTS)[0]
                offender.penalty_sec += pen
                print(f"⚖️  Lap {int(offender.current_lap):02d} | Stewards: +{pen} s Time Penalty For {offender.driver.name} {offender.driver.number} (Contact With {other.driver.name} At {seg_name})")
            else:
                print(f"⚖️  Lap {int(offender.current_lap):02d} | Stewards: No Further Action (Racing Incident — {offender.driver.name} & {other.driver.name} At {seg_name})")
    def update_dynamic_mode(self,car):
        if self.sc_active:
            car.set_driving_mode(300,announce=False)
            return
        if self.sc_end_lap > 0 and car.current_lap <= self.sc_end_lap:
            car.set_driving_mode(200,announce=False)
            return
        active = sorted([c for c in self.cars if c.status == "Running" and not c.finished],key=lambda c:-c.total_dist)
        if car not in active:
            return
        idx = active.index(car)
        base_lap_s = float(np.median(car.clean_lap_times[-CAL.STRATEGY.LAP_SAMPLE_WIN:])) if len(car.clean_lap_times) > 0 else CAL.SIM.LAP_TIME_REF
        ref_v = max(CAL.RACE.REF_SPEED_FLOOR_MS,car.lap_length_m/max(CAL.RACE.REF_LAP_FLOOR_S,base_lap_s))
        gap_ahead_s = (active[idx-1].total_dist-car.total_dist)/ref_v if idx > 0 else 999.0
        gap_behind_s = (car.total_dist-active[idx+1].total_dist)/ref_v if idx+1 < len(active) else 999.0
        wear = car.tire.wear*CAL.TIRE.WEAR_MULT
        rem_laps = max(0,self.laps-car.laps_completed)
        stint_age = car.current_lap-car.stint_start_lap
        podium_fight = (idx <= 2 or (idx == 3 and gap_ahead_s <= CAL.RACE.MODE_PODIUM_CHASE_GAP_S)) and (gap_ahead_s <= CAL.RACE.MODE_PODIUM_FIGHT_GAP_S or gap_behind_s <= CAL.RACE.MODE_PODIUM_FIGHT_GAP_S)
        if car.engine.health <= CAL.RACE.MODE_CRITICAL_ENG_HEALTH:
            car.set_driving_mode(301,announce=False)
        elif car.engine.health <= CAL.RACE.MODE_CONSERVE_ENG_HEALTH:
            if podium_fight:
                if rem_laps <= CAL.RACE.MODE_LATE_PUSH_LAPS and gap_ahead_s <= CAL.RACE.MODE_LATE_PUSH_GAP_S:
                    car.set_driving_mode(100,announce=False)
                elif gap_behind_s <= CAL.RACE.MODE_DEFEND_GAP_S:
                    car.set_driving_mode(102,announce=False)
                else:
                    car.set_driving_mode(200,announce=False)
            else:
                car.set_driving_mode(301,announce=False)
        elif car.laps_completed >= CAL.RACE.MODE_BATTLE_MIN_LAP and gap_ahead_s <= CAL.RACE.MODE_ATTACK_GAP_S and wear < CAL.RACE.MODE_ATTACK_MAX_WEAR:
            car.set_driving_mode(100,announce=False)
        elif car.laps_completed >= CAL.RACE.MODE_BATTLE_MIN_LAP and gap_behind_s <= CAL.RACE.MODE_DEFEND_GAP_S and wear < CAL.RACE.MODE_DEFEND_MAX_WEAR:
            car.set_driving_mode(102,announce=False)
        elif (
            (car.pit_stops > 0 and stint_age <= CAL.RACE.MODE_OUTLAP_STINT_AGE and idx > 0 and gap_ahead_s <= CAL.RACE.MODE_OUTLAP_GAP_S and car.engine.health > CAL.RACE.MODE_OUTLAP_MIN_ENG)
            or (car.laps_completed >= CAL.RACE.MODE_CHASE_MIN_LAP and idx > 0 and gap_ahead_s <= CAL.RACE.MODE_CHASE_GAP_S and wear < CAL.RACE.MODE_CHASE_MAX_WEAR and car.engine.health > CAL.RACE.MODE_CHASE_MIN_ENG)
        ):
            car.set_driving_mode(101,announce=False)
        elif wear >= CAL.RACE.MODE_NURSE_MIN_WEAR and gap_ahead_s > CAL.RACE.MODE_NURSE_CLEAR_GAP_S and gap_behind_s > CAL.RACE.MODE_NURSE_CLEAR_GAP_S:
            car.set_driving_mode(302,announce=False)
        elif idx == 0 and gap_behind_s >= CAL.RACE.MODE_CONSERVE_GAP_S and car.laps_completed >= CAL.RACE.MODE_CRUISE_MIN_LAP:
            p2_pits = active[1].pit_stops if len(active) > 1 else car.pit_stops
            if car.pit_stops >= p2_pits or rem_laps <= CAL.RACE.MODE_CRUISE_FINAL_LAPS:
                car.set_driving_mode(300 if (wear >= CAL.RACE.MODE_CRUISE_FULL_WEAR or car.engine.health <= CAL.RACE.MODE_CRUISE_FULL_ENG) else 301,announce=False)
            else:
                car.set_driving_mode(200,announce=False)
        else:
            car.set_driving_mode(200,announce=False)
    def try_deploy_safety_car(self,reason):
        if self.sc_active or self.checkered_flag or self.leader_lap >= self.laps-CAL.RACE.SC_CUTOFF_LAPS:
            return
        prob = CAL.RACE.SC_DEPLOY_PROB_CRASH if reason == "crash" else (CAL.RACE.SC_DEPLOY_PROB_MECH if reason == "mech" else 0.0)
        if prob > 0.0 and random.random() < prob:
            dur = random.randint(CAL.RACE.SC_DURATION_LAPS_RANGE[0],CAL.RACE.SC_DURATION_LAPS_RANGE[1])
            self.sc_active = True
            self.sc_end_lap = min(self.laps-1,self.leader_lap+dur)
            self.sc_count += 1
            for c in self.cars:
                if c.status == "Running" and not c.finished:
                    c.set_driving_mode(300,announce=False)
            print(f"🚨 Lap {self.leader_lap:02d} | Race Control: Safety Car Deployed! (Target Restart: Lap {self.sc_end_lap:02d})")
            self.print_live_tower(self.leader_lap,tag="Safety Car Deployed")
    def update_interactions(self):
        for c in self.cars:
            c.aero_drag_mult = 1.0
            c.aero_df_mult = 1.0
            c.dirty_air_factor = 0.0
            self.speed_caps[c] = None
        on_track = [c for c in self.cars if c.status == "Running" and not c.finished and not c.in_pit and c.pit_wait_timer <= 0.0]
        if len(on_track) <= 1:
            if len(on_track) == 1 and self.sc_active:
                self.speed_caps[on_track[0]] = CAL.RACE.SC_TARGET_SPEED
            return
        if self.sc_active:
            ordered = sorted(on_track,key=lambda c:-c.total_dist)
            self.speed_caps[ordered[0]] = CAL.RACE.SC_TARGET_SPEED
            for i in range(1,len(ordered)):
                car = ordered[i]
                ahead = ordered[i-1]
                gap_m = ahead.total_dist-car.total_dist
                if gap_m < CAL.RACE.SC_BUNCH_GAP_M:
                    self.speed_caps[car] = min(CAL.RACE.SC_TARGET_SPEED,max(CAL.RACE.SC_MIN_SPEED,ahead.speed-CAL.RACE.SC_BUNCH_SLOW_DV))
                elif gap_m <= CAL.RACE.SC_MERGE_DIST_M:
                    self.speed_caps[car] = CAL.RACE.SC_TARGET_SPEED
                elif gap_m <= CAL.RACE.SC_CATCHUP_DIST_M:
                    frac = (gap_m-CAL.RACE.SC_MERGE_DIST_M)/max(1.0,CAL.RACE.SC_CATCHUP_DIST_M-CAL.RACE.SC_MERGE_DIST_M)
                    self.speed_caps[car] = CAL.RACE.SC_TARGET_SPEED+(frac*CAL.RACE.SC_CATCHUP_SPEED_ADD)
                else:
                    self.speed_caps[car] = None
            return
        lap_len = on_track[0].lap_length_m
        circ = sorted(on_track,key=lambda c:(c.current_lap_dist%lap_len,c.total_dist))
        n = len(circ)
        race_ranks = {c:i for i,c in enumerate(sorted(on_track,key=lambda x:-x.total_dist),1)}
        for idx,car in enumerate(circ):
            ahead = circ[(idx+1)%n]
            if ahead is car:
                continue
            gap_m = (ahead.current_lap_dist-car.current_lap_dist)%lap_len
            if gap_m <= 0.0 or gap_m > CAL.RACE.INTERACT_MAX_DIST_M:
                continue
            if car.seg_type == "Straight" and CAL.RACE.SLIPSTREAM_MIN_DIST <= gap_m <= CAL.RACE.SLIPSTREAM_MAX_DIST:
                prox = 1.0-((gap_m-CAL.RACE.SLIPSTREAM_MIN_DIST)/(CAL.RACE.SLIPSTREAM_MAX_DIST-CAL.RACE.SLIPSTREAM_MIN_DIST))
                car.aero_drag_mult = round(1.0-(prox*CAL.RACE.SLIPSTREAM_MAX_DRAG_RED),4)
            if car.seg_type == "Corner" and CAL.RACE.DIRTY_AIR_MIN_DIST <= gap_m <= CAL.RACE.DIRTY_AIR_MAX_DIST:
                prox = 1.0-((gap_m-CAL.RACE.DIRTY_AIR_MIN_DIST)/(CAL.RACE.DIRTY_AIR_MAX_DIST-CAL.RACE.DIRTY_AIR_MIN_DIST))
                car.dirty_air_factor = round(prox,4)
                car.aero_df_mult = round(1.0-(prox*CAL.RACE.DIRTY_AIR_MAX_DF_LOSS),4)
            dist_delta = car.total_dist-ahead.total_dist
            if dist_delta > (lap_len*0.5):
                if gap_m <= CAL.RACE.BLUE_FLAG_DIST_M:
                    ahead.blue_flag_timer = max(ahead.blue_flag_timer,CAL.RACE.BLUE_FLAG_YIELD_DUR)
                    if race_ranks.get(car,99) == 1:
                        pair_key = (car.driver.number,ahead.driver.number)
                        if self.race_clock-self.blue_flag_log.get(pair_key,-999.0) >= CAL.RACE.BLUE_FLAG_COOLDOWN_S:
                            self.blue_flag_log[pair_key] = self.race_clock
                            print(f"🔵 Lap {int(car.current_lap):02d} | Blue Flag: {ahead.driver.name} {ahead.driver.number} Yields To {car.driver.name} {car.driver.number} At {car.seg_name}")
                continue
            if dist_delta < -(lap_len*0.5):
                if gap_m <= CAL.RACE.MIN_FOLLOW_GAP_M:
                    self.speed_caps[car] = max(CAL.RACE.TRAFFIC_MIN_SPEED,ahead.speed-CAL.RACE.BACKMARKER_SLOW_DV)
                continue
            if car.total_dist < CAL.RACE.START_CLEAN_ZONE_M:
                continue
            if self.sc_end_lap > 0 and (car.current_lap < self.sc_end_lap or ahead.current_lap < self.sc_end_lap):
                if gap_m <= CAL.RACE.MIN_FOLLOW_GAP_M:
                    self.speed_caps[car] = max(CAL.RACE.TRAFFIC_MIN_SPEED,ahead.speed-CAL.RACE.TRAFFIC_HOLD_DV)
                continue
            if car.total_dist >= ahead.total_dist:
                continue
            valid_zone = (car.seg_type == "Straight" and car.seg_length >= CAL.RACE.OVERTAKE_MIN_STRAIGHT_M) or (car.seg_type == "Corner" and car.seg_length >= CAL.RACE.OVERTAKE_MIN_CORNER_M)
            pair_key = tuple(sorted((car.driver.number,ahead.driver.number)))
            pair_ready = (self.race_clock-self.pair_cooldowns.get(pair_key,-999.0)) >= CAL.RACE.PAIR_OVERTAKE_COOLDOWN_S
            atk_band = car.driving_mode//100
            def_band = ahead.driving_mode//100
            ahead_mistake = ahead.driver.active_mistake_timer > 0.0
            ahead_battling = (ahead.battle_timer > 0.0 and car.battle_timer <= 0.0 and ahead.chain_passes == 0)
            dv = car.speed-ahead.speed
            tow_bonus = CAL.RACE.OVERTAKE_TOW_BONUS_DV if (gap_m <= CAL.RACE.BLOCK_TRIGGER_DIST_M and car.seg_type == "Straight" and car.aero_drag_mult < CAL.RACE.OVERTAKE_TOW_DRAG_THRESH) else 0.0
            effective_dv = dv+tow_bonus
            req_dv = CAL.RACE.OVERTAKE_CONSERVE_DV if (atk_band == 3 and not ahead_mistake) else CAL.RACE.OVERTAKE_MIN_SPEED_DIFF
            if car.seg_type == "Corner" and not ahead_mistake:
                req_dv += CAL.RACE.OVERTAKE_CORNER_EXTRA_DV
            if (valid_zone or ahead_mistake) and gap_m <= CAL.RACE.OVERTAKE_ZONE_DIST_M and car.overtake_cooldown <= 0.0 and ahead.victim_cooldown <= 0.0 and (pair_ready or ahead_mistake) and (effective_dv >= req_dv or ahead_mistake):
                seg_rem = (car.seg_start_dist+car.seg_length)-car.current_lap_dist
                safe_margin = max(car.seg_brake_dist,CAL.RACE.OVERTAKE_SAFE_BRAKE_MARGIN_M) if car.seg_type == "Straight" else max(car.seg_brake_dist,5.0)
                next_ahead = circ[(idx+2)%n] if n > 2 else None
                ahead_room = (((next_ahead.current_lap_dist-ahead.current_lap_dist)%lap_len)-CAL.RACE.MIN_PHYSICAL_GAP_M) if (next_ahead is not None and next_ahead is not car) else 999.0
                max_fwd = min(max(0.0,seg_rem-safe_margin),max(0.0,gap_m+ahead_room))
                avail_pull = max(0.0,(ahead.current_lap_dist-ahead.seg_start_dist)-1.0)
                total_shift = gap_m+CAL.RACE.OVERTAKE_PASS_MARGIN_M
                fwd = min(max_fwd,total_shift*0.5)
                bwd = total_shift-fwd
                if bwd > avail_pull:
                    bwd = avail_pull
                    fwd = total_shift-bwd
                if fwd > max_fwd or bwd > avail_pull:
                    self.speed_caps[car] = max(CAL.RACE.TRAFFIC_MIN_SPEED,ahead.speed-CAL.RACE.TRAFFIC_HOLD_DV)
                    continue
                atk_skill = (car.driver.val_attack*CAL.RACE.COMBAT_PRIMARY_W)+(car.driver.val_aggression*CAL.RACE.COMBAT_SECONDARY_W)+(car.driver.confidence*CAL.RACE.COMBAT_ATK_CONF_W)
                def_skill = (ahead.driver.val_defence*CAL.RACE.COMBAT_PRIMARY_W)+(ahead.driver.val_consistency*CAL.RACE.COMBAT_SECONDARY_W)+(ahead.driver.confidence*CAL.RACE.COMBAT_DEF_CONF_W)
                mode_mod = 0.0
                if atk_band == 1:
                    mode_mod += CAL.RACE.OVERTAKE_ATK_MODE_BASE+(atk_skill*CAL.RACE.OVERTAKE_ATK_MODE_SCALE)
                if def_band == 3:
                    mode_mod += CAL.RACE.OVERTAKE_DEF_CONSERVE_BONUS
                elif def_band == 1:
                    mode_mod -= (CAL.RACE.OVERTAKE_DEF_MODE_BASE+(def_skill*CAL.RACE.OVERTAKE_DEF_MODE_SCALE))
                if ahead_mistake:
                    mode_mod += CAL.RACE.OVERTAKE_COMPROMISED_BONUS*2.0
                elif ahead_battling:
                    mode_mod += CAL.RACE.OVERTAKE_COMPROMISED_BONUS*0.5
                pass_prob = CAL.RACE.OVERTAKE_BASE_PROB+(effective_dv*CAL.RACE.OVERTAKE_SPEED_SCALE)+((atk_skill-def_skill)*CAL.RACE.OVERTAKE_SKILL_DIFF_SCALE)+mode_mod
                if car.seg_type == "Corner" and not ahead_mistake:
                    pass_prob *= CAL.RACE.OVERTAKE_CORNER_PENALTY
                pass_prob = max(CAL.RACE.OVERTAKE_PROB_BOUNDS[0],min(CAL.RACE.OVERTAKE_PROB_BOUNDS[1],pass_prob))
                duel_intensity = 1.0
                if atk_band == 1 or def_band == 1:
                    duel_intensity = CAL.RACE.DUEL_RISK_MULT
                elif atk_band == 3 or def_band == 3 or ahead_mistake:
                    duel_intensity = CAL.RACE.DUEL_LOW_RISK_MULT
                craft_shield = CAL.RACE.CRAFT_SHIELD_BASE-(CAL.RACE.CRAFT_SHIELD_SCALE*((car.driver.val_attack+ahead.driver.val_defence)*0.5))
                agg_scale = (CAL.RACE.CONTACT_AGG_BASE+(car.driver.val_aggression*CAL.RACE.CONTACT_AGG_SCALE))*(CAL.RACE.CONTACT_CORNER_MULT if car.seg_type == "Corner" else CAL.RACE.CONTACT_STRAIGHT_MULT)*duel_intensity*craft_shield
                crash_prob = CAL.RACE.CRASH_CONTACT_BASE_PROB*agg_scale
                clip_prob = CAL.RACE.WING_CLIP_BASE_PROB*agg_scale
                roll = random.random()
                if roll < crash_prob:
                    car.overtake_cooldown = CAL.RACE.OVERTAKE_COOLDOWN_S
                    self.pair_cooldowns[pair_key] = self.race_clock
                    victim = car if random.random() < CAL.RACE.CRASH_ATTACKER_VICTIM_PROB else ahead
                    survivor = ahead if victim is car else car
                    victim.chassis.front_wing_health = REG.CHASSIS.FW_HEALTH_STATES[2]
                    victim.status = f"❌ Lap {int(victim.current_lap):02d} | {victim.driver.name} {victim.driver.number} ({victim.constructor}) | DNF: Collision With {survivor.driver.name} At {car.seg_name}"
                    print(victim.status)
                    survivor.battle_timer = max(survivor.battle_timer,CAL.RACE.BATTLE_OVERTAKEN_DUR)
                    survivor.battle_mult = min(survivor.battle_mult,CAL.RACE.BATTLE_OVERTAKEN_MULT)
                    self.adjudicate_stewards(survivor,victim,car.seg_name,is_crash_dnf=True,is_corner=(car.seg_type == "Corner"))
                    self.try_deploy_safety_car("crash")
                    continue
                if roll < (crash_prob+clip_prob):
                    car.overtake_cooldown = CAL.RACE.OVERTAKE_COOLDOWN_S
                    self.pair_cooldowns[pair_key] = self.race_clock
                    if car.chassis.front_wing_health == REG.CHASSIS.FW_HEALTH_STATES[0]:
                        car.chassis.front_wing_health = REG.CHASSIS.FW_HEALTH_STATES[1]
                    else:
                        car.chassis.front_wing_health = REG.CHASSIS.FW_HEALTH_STATES[2]
                    car.driver.update_confidence(-CAL.DRIVER.CONF_OFFTRACK_DROP)
                    car.battle_timer = max(car.battle_timer,CAL.RACE.BATTLE_BLOCKED_DUR)
                    car.battle_mult = min(car.battle_mult,CAL.RACE.BATTLE_BLOCKED_MULT)
                    ahead.battle_timer = max(ahead.battle_timer,CAL.RACE.BATTLE_DEFENDER_DUR)
                    ahead.battle_mult = min(ahead.battle_mult,CAL.RACE.BATTLE_DEFENDER_MULT)
                    print(f"💥 Lap {int(car.current_lap):02d} | {car.driver.name} {car.driver.number} Clipped {ahead.driver.name} {ahead.driver.number} At {car.seg_name} — Front Wing Damaged!")
                    self.adjudicate_stewards(car,ahead,car.seg_name,is_crash_dnf=False,is_corner=(car.seg_type == "Corner"))
                    continue
                new_p = race_ranks.get(ahead,1)
                if random.random() < pass_prob:
                    car.current_lap_dist += fwd
                    car.total_dist += fwd
                    ahead.current_lap_dist -= bwd
                    ahead.total_dist -= bwd
                    if ahead.battle_timer <= 0.0 and not ahead_mistake:
                        ahead.speed = max(CAL.RACE.OVERTAKEN_MIN_SPEED,ahead.speed-CAL.RACE.OVERTAKEN_SPEED_DROP)
                    car.overtakes += 1
                    car.overtake_cooldown = CAL.RACE.OVERTAKE_COOLDOWN_S
                    ahead.overtake_cooldown = CAL.RACE.OVERTAKE_COOLDOWN_S*CAL.RACE.OVERTAKEN_COOLDOWN_MULT
                    ahead.chain_passes += 1
                    if ahead.chain_passes >= 2:
                        ahead.victim_cooldown = CAL.RACE.VICTIM_SHIELD_S
                    self.pair_cooldowns[pair_key] = self.race_clock
                    if not hasattr(self,"track_pair_lead"):
                        self.track_pair_lead = {}
                    self.track_pair_lead[pair_key] = car.driver.number
                    car.driver.update_confidence(+CAL.DRIVER.CONF_OVERTAKE_GAIN)
                    ahead.driver.update_confidence(-CAL.DRIVER.CONF_OVERTAKEN_DROP)
                    if not ahead_mistake and def_band != 3:
                        car.battle_timer = max(car.battle_timer,CAL.RACE.BATTLE_PASSER_DUR)
                        car.battle_mult = min(car.battle_mult,CAL.RACE.BATTLE_PASSER_MULT)
                        ahead.battle_timer = max(ahead.battle_timer,CAL.RACE.BATTLE_OVERTAKEN_DUR)
                        ahead.battle_mult = min(ahead.battle_mult,CAL.RACE.BATTLE_OVERTAKEN_MULT)
                    print(f"⚔️  Lap {int(car.current_lap):02d} | {car.driver.name} {car.driver.number} Passed {ahead.driver.name} {ahead.driver.number} For P{new_p:02d} At {car.seg_name}")
                    continue
                car.overtake_cooldown = CAL.RACE.OVERTAKE_COOLDOWN_S
                self.pair_cooldowns[pair_key] = self.race_clock-(CAL.RACE.PAIR_OVERTAKE_COOLDOWN_S*CAL.RACE.DEFEND_PAIR_COOLDOWN_REFUND)
                ahead.battle_timer = max(ahead.battle_timer,CAL.RACE.BATTLE_DEFENDER_DUR)
                ahead.battle_mult = min(ahead.battle_mult,CAL.RACE.BATTLE_DEFENDER_MULT)
                ahead.driver.update_confidence(+CAL.DRIVER.CONF_DEFEND_GAIN)
                car.battle_timer = max(car.battle_timer,CAL.RACE.BATTLE_BLOCKED_DUR)
                car.battle_mult = min(car.battle_mult,CAL.RACE.BATTLE_BLOCKED_MULT)
                self.speed_caps[car] = max(CAL.RACE.TRAFFIC_MIN_SPEED,ahead.speed-CAL.RACE.DEFEND_BLOCK_DV)
                print(f"🛡️  Lap {int(car.current_lap):02d} | {ahead.driver.name} {ahead.driver.number} Defends P{new_p:02d} From {car.driver.name} {car.driver.number} At {car.seg_name}")
                continue
            if gap_m <= CAL.RACE.MIN_FOLLOW_GAP_M:
                self.speed_caps[car] = max(CAL.RACE.TRAFFIC_MIN_SPEED,ahead.speed-CAL.RACE.FOLLOW_SLOW_DV)
                if gap_m < CAL.RACE.MIN_PHYSICAL_GAP_M and ahead.driver.active_mistake_timer <= 0.0:
                    push_back = CAL.RACE.MIN_PHYSICAL_GAP_M-gap_m
                    car.current_lap_dist = max(car.seg_start_dist,car.current_lap_dist-push_back)
                    car.total_dist -= push_back
                    car.speed = min(car.speed,ahead.speed)
            elif gap_m <= CAL.RACE.BLOCK_TRIGGER_DIST_M and car.speed > ahead.speed:
                self.speed_caps[car] = ahead.speed+CAL.RACE.BLOCK_SPEED_MARGIN
        if not hasattr(self,"track_pair_lead"):
            self.track_pair_lead = {}
        curr_order = sorted(on_track,key=lambda x:-x.total_dist)
        if self.sc_active:
            self.track_pair_lead.clear()
        else:
            active_nums = {c.driver.number for c in on_track}
            for pk in [k for k in self.track_pair_lead if k[0] not in active_nums or k[1] not in active_nums]:
                del self.track_pair_lead[pk]
            max_org_gap = lap_len*CAL.RACE.ORGANIC_PASS_LAP_FRAC
            confirm_gap = 4.0
            for i,car in enumerate(curr_order):
                if car.total_dist < CAL.RACE.START_CLEAN_ZONE_M:
                    continue
                for j in range(i+1,min(i+4,len(curr_order))):
                    behind = curr_order[j]
                    gap_d = car.total_dist-behind.total_dist
                    pair_key = tuple(sorted((car.driver.number,behind.driver.number)))
                    if gap_d >= max_org_gap:
                        self.track_pair_lead.pop(pair_key,None)
                        continue
                    if self.sc_end_lap > 0 and (car.current_lap < self.sc_end_lap or behind.current_lap < self.sc_end_lap):
                        continue
                    if behind.seg_idx == 0 and behind.speed < REG.SPORT.PIT_LANE_SPEED+25.0:
                        self.track_pair_lead[pair_key] = car.driver.number
                        continue
                    if gap_d < confirm_gap:
                        continue
                    prev_leader = self.track_pair_lead.get(pair_key)
                    if prev_leader is None:
                        self.track_pair_lead[pair_key] = car.driver.number
                    elif prev_leader != car.driver.number:
                        self.track_pair_lead[pair_key] = car.driver.number
                        if (self.race_clock-self.pair_cooldowns.get(pair_key,-999.0)) >= CAL.RACE.ORGANIC_PASS_COOLDOWN_S:
                            car.overtakes += 1
                            self.pair_cooldowns[pair_key] = self.race_clock
                            print(f"⚔️  Lap {int(car.current_lap):02d} | {car.driver.name} {car.driver.number} Passed {behind.driver.name} {behind.driver.number} For P{i+1:02d} At {car.seg_name}")
    def print_live_tower(self,lap_num,tag=None):
        ordered = self.get_race_order(apply_penalties=False)
        leader = ordered[0]
        w = 138
        bar = "─"*w
        wet_pct = round(self.session_weather[min(lap_num-1,self.laps-1)]*100)
        extra = f" | 🚨 {tag}" if tag else (" | 🚨 Safety Car" if self.sc_active else "")
        print(f"\n{bar}")
        print(f"⏱️  Live Timing | Lap {lap_num:02d}/{self.laps:02d} | {self.track.GP} | Wetness: %{wet_pct:02d}{extra}")
        print(bar)
        print(f"{'Pos.':<6}{'Grid':<6}{'No.':<5}{'Driver':<26}{'Constructor':<38}{'Gap':<11}{'Tire':<10}{'Pits':<6}{'Mode':<6}{'Penalty':<9}{'Status'}")
        print(bar)
        for idx,c in enumerate(ordered,1):
            if c.status != "Running" and not c.finished:
                gap_str = "-"
                st_str = f"DNF (L{int(c.current_lap):02d})"
            elif idx == 1:
                gap_str = "Leader"
                st_str = "Pit" if (c.in_pit or c.pit_wait_timer > 0.0) else "Running"
            else:
                lap_diff = leader.laps_completed-c.laps_completed
                dist_gap = max(0.0,leader.total_dist-c.total_dist)
                if lap_diff >= 1 and dist_gap >= c.lap_length_m:
                    l_down = int(dist_gap//c.lap_length_m)
                    gap_str = f"+{l_down} Lap" if l_down == 1 else f"+{l_down} Laps"
                else:
                    base_lap_s = float(np.median(leader.clean_lap_times[-CAL.STRATEGY.LAP_SAMPLE_WIN:])) if len(leader.clean_lap_times) > 0 else CAL.SIM.LAP_TIME_REF
                    ref_v = max(CAL.RACE.REF_SPEED_FLOOR_MS,leader.lap_length_m/max(CAL.RACE.REF_LAP_FLOOR_S,base_lap_s))
                    gap_str = f"+{dist_gap/ref_v:.3f}s"
                st_str = "Pit" if (c.in_pit or c.pit_wait_timer > 0.0) else "Running"
            life = max(0,int(100*(1.0-(c.tire.wear*CAL.TIRE.WEAR_MULT))))
            tire_str = f"{c.tire.spec[0]} (%{life:02d})"
            pos_str = f"P{idx:02d}"
            grid_str = f"P{c.grid_pos:02d}"
            pen_str = f"+{int(c.penalty_sec)} s" if c.penalty_sec > 0 else "None"
            print(f"{pos_str:<6}{grid_str:<6}{c.driver.number:<5}{c.driver.name:<26}{c.constructor:<38}{gap_str:<11}{tire_str:<10}{c.pit_stops:<6}{c.driving_mode:<6}{pen_str:<9}{st_str}")
        print(bar)
    def format_dnf_label(self,status_str):
        raw = status_str.split("DNF: ")[-1] if "DNF: " in status_str else "DNF"
        if raw.startswith("Collision"):
            return "Collision"
        if raw.startswith("Driver Error"):
            return "Crash"
        if raw.startswith("No Spare Front Wing"):
            return "No Spare Wing"
        if raw.startswith("Out Of Usable Tires"):
            return "No Tires"
        if " (" in raw:
            return raw.split(" (")[0]
        return raw[:18]
    def print_final_classification(self):
        ordered = self.get_race_order(apply_penalties=True)
        leader = ordered[0]
        leader_adj = (leader.finish_time+leader.penalty_sec) if leader.finished else None
        w = 136
        bar = "═"*w
        sub = "─"*w
        print(f"\n{bar}")
        print(f"🏆 Grand Prix | Final Race Classification | {self.track.GP} ({self.laps} Laps)")
        print(sub)
        print(f"{'Pos.':<6}{'Grid':<6}{'No.':<5}{'Driver':<26}{'Constructor':<38}{'Time / Gap':<13}{'Best':<10}{'Pits':<5}{'Ovt.':<5}{'Penalty':<9}{'Status'}")
        print(sub)
        results = []
        fastest_car = None
        for idx,c in enumerate(ordered,1):
            if c.best_lap_raw is not None and (fastest_car is None or c.best_lap_raw < fastest_car.best_lap_raw):
                fastest_car = c
            if not c.finished:
                time_str = f"DNF (L{int(c.current_lap):02d})"
                st_str = self.format_dnf_label(c.status)
            elif idx == 1:
                time_str = format_session_time(c.finish_time+c.penalty_sec)
                st_str = "Finished"
            elif c.laps_completed < leader.laps_completed:
                l_down = leader.laps_completed-c.laps_completed
                time_str = f"+{l_down} Lap" if l_down == 1 else f"+{l_down} Laps"
                st_str = "Finished"
            else:
                time_str = f"+{(c.finish_time+c.penalty_sec)-leader_adj:.3f}s"
                st_str = "Finished"
            best_str = format_session_time(c.best_lap_raw) if c.best_lap_raw is not None else "No Time"
            pos_str = f"P{idx:02d}"
            grid_str = f"P{c.grid_pos:02d}"
            pen_str = f"+{int(c.penalty_sec)} s" if c.penalty_sec > 0 else "None"
            print(f"{pos_str:<6}{grid_str:<6}{c.driver.number:<5}{c.driver.name:<26}{c.constructor:<38}{time_str:<13}{best_str:<10}{c.pit_stops:<5}{c.overtakes:<5}{pen_str:<9}{st_str}")
            results.append({
                "pos": idx,
                "grid": c.grid_pos,
                "car": c,
                "driver": c.driver.name,
                "number": c.driver.number,
                "constructor": c.constructor,
                "laps": c.laps_completed,
                "finish_time": (c.finish_time+c.penalty_sec) if c.finished else None,
                "penalty_sec": c.penalty_sec,
                "best_lap_raw": c.best_lap_raw,
                "best_compound": c.best_compound,
                "pits": c.pit_stops,
                "overtakes": c.overtakes,
                "status": "OK" if c.finished else "DNF"
            })
        print(sub)
        if fastest_car is not None:
            print(f"🟣 Fastest Lap: {fastest_car.driver.name} {fastest_car.driver.number} ({fastest_car.constructor}) — {format_session_time(fastest_car.best_lap_raw)} (L{fastest_car.best_lap_num:02d}, {fastest_car.best_compound}) | Safety Cars: {self.sc_count}")
        print(bar)
        return results
    def run_race(self):
        w = 138
        wet_pct = round((sum(self.session_weather)/len(self.session_weather))*100)
        print(f"\n{'─'*w}")
        print(f"🚦 Grand Prix Start | {self.track.GP} | {self.laps} Laps | Avg. Track Wetness: %{wet_pct:02d}")
        print(f"{'─'*w}")
        n_rows = math.ceil(len(self.cars)/2)
        print(f"🏁 Starting Grid | {len(self.cars)} Cars · {n_rows} Rows")
        print(f"{'─'*w}")
        for r_idx,i in enumerate(range(0,len(self.cars),2),1):
            c1 = self.cars[i]
            s1 = f"P{c1.grid_pos:02d}  {c1.driver.number:<4} {c1.driver.name:<23} {c1.crew.brand:<23} ({c1.tire.spec[0]})"
            if i+1 < len(self.cars):
                c2 = self.cars[i+1]
                s2 = f"P{c2.grid_pos:02d}  {c2.driver.number:<4} {c2.driver.name:<23} {c2.crew.brand:<23} ({c2.tire.spec[0]})"
                print(f"Row {r_idx:02d}  |  {s1}  |  {s2}")
            else:
                print(f"Row {r_idx:02d}  |  {s1}  |")
        print(f"{'─'*w}")
        scan_freq = max(1,int((1.0/DT)/CAL.SIM.RADAR_SCAN_FREQ))
        while True:
            active_cars = [c for c in self.cars if c.status == "Running" and not c.finished]
            if len(active_cars) == 0:
                break
            if self.tick_count%scan_freq == 0:
                self.update_interactions()
            global_wet = self.session_weather[min(self.leader_lap-1,self.laps-1)]
            for car in active_cars:
                car.weather_seq[car.current_lap-1] = global_wet
                busy_until = self.team_pit_busy_until.get(car.constructor,0.0)
                events = car.step_tick(
                    self.track,"Race",self.laps,
                    speed_cap=self.speed_caps.get(car),
                    team_pit_busy_until=busy_until,
                    sc_active=self.sc_active,
                    finish_after_lap=self.checkered_flag
                )
                for ev in events:
                    kind = ev[0]
                    if kind == "pit_box_enter":
                        self.team_pit_busy_until[car.constructor] = max(busy_until,ev[1])
                    elif kind == "pit_done":
                        print(ev[1])
                        self.update_dynamic_mode(car)
                    elif kind == "incident":
                        print(ev[2])
                    elif kind == "dnf":
                        print(ev[2])
                        self.try_deploy_safety_car(ev[1])
                    elif kind == "lap_done":
                        comp_lap = ev[1]
                        if comp_lap >= self.laps and not self.checkered_flag:
                            self.checkered_flag = True
                            self.winner_time = car.finish_time
                            print(f"🏁 Lap {comp_lap:02d} | {car.driver.name} {car.driver.number} ({car.constructor}) Takes The Checkered Flag! ({format_session_time(car.finish_time)})")
                        if comp_lap+1 > self.leader_lap and comp_lap < self.laps:
                            self.leader_lap = comp_lap+1
                            sc_restarted_now = False
                            if self.sc_active and self.leader_lap >= self.sc_end_lap:
                                if not self.is_sc_field_bunched() and self.leader_lap < self.laps-CAL.RACE.SC_CUTOFF_LAPS:
                                    self.sc_end_lap += 1
                                    print(f"🚨 Lap {self.leader_lap:02d} | Race Control: Safety Car Extended 1 Lap — Field Still Bunching Up (New Target: Lap {self.sc_end_lap:02d})")
                                else:
                                    self.sc_active = False
                                    sc_restarted_now = True
                                    print(f"🟢 Lap {self.leader_lap:02d} | Race Control: Safety Car In This Lap — Green Flag Racing Resumes!")
                                    for c in self.cars:
                                        if c.status == "Running" and not c.finished:
                                            c.set_driving_mode(200,announce=False)
                                    self.last_tower_lap = comp_lap
                                    self.print_live_tower(self.leader_lap,tag="Green Flag Restart")
                            if not sc_restarted_now and self.live_interval > 0 and comp_lap%self.live_interval == 0 and comp_lap > self.last_tower_lap:
                                self.last_tower_lap = comp_lap
                                self.print_live_tower(comp_lap)
                        if not car.finished:
                            self.update_dynamic_mode(car)
            self.race_clock += DT
            self.tick_count += 1
        if TELEMETRY_OUTPUT or SAFETY_OUTPUT:
            for c in self.cars:
                c.export_telemetry(self.track,"Race",self.laps)
        return self.print_final_classification()
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
def prepare_car_for_next_session(car):
    car.status = "Running"
    car.engine.health = 100.0
    car.transmission.health = 100.0
    car.brakes.health = 100.0
    car.brakes.temp = CAL.BRAKE.PREHEAT_TEMP
    car.speed = 0.0
    car.current_gear = 1
    car.shift_timer = 0.0
    car.current_lap = 1
    car.current_lap_dist = 0.0
    car.current_lap_time = 0.0
    car.lockup_compromise = False
    car.pit_call = False
    car.planned_pit_compound = None
    replaced,no_spare_dnf = car.replace_front_wing()
    if replaced:
        print(f"🔧 {car.driver.name} {car.driver.number} ({car.constructor}) | Garage: Front Wing Replaced ({car.crew.spare_front_wings} Spare Left)")
    elif no_spare_dnf:
        print(car.status)
    return not no_spare_dnf
def await_session_clearance(session_name,track):
    w = 124
    bar = "─"*w
    print(f"\n{bar}")
    print(f"🚦 Race Control | {track.GP} — {session_name} Ready For Green Light")
    print(bar)
    while True:
        sys.__stdout__.write(f"📡 Pitwall: Parc fermé and garage checks complete. Press [F] to launch {session_name}: ")
        sys.__stdout__.flush()
        if input().strip().upper() == "F":
            break
def run_session(entry_list,track,mode,skip_scrutineering=False):
    if mode == "Circuit Info":
        print_circuit_info()
        return []
    if mode == "Grid Info":
        print_grid_info(entry_list)
        return []
    if mode == "Competition Info":
        print_competition_info(entry_list)
        return []
    cleared = list(entry_list) if skip_scrutineering else SCRUTINEERING(entry_list)
    if len(cleared) == 0:
        print("❌ No legal cars cleared scrutineering.")
        return []
    w = 124
    if mode == "Free Practice":
        session_weather = generate_weather_seq(track,track.target_lap)
        wet_pct = round((sum(session_weather)/len(session_weather))*100)
        print(f"\n{'─'*w}")
        print(f"⏱️  Free Practice Session | {track.GP} | {track.target_lap} Laps | Avg. Track Wetness: %{wet_pct:02d}")
        print(f"{'─'*w}")
        results = []
        for car in cleared:
            car.weather_seq = list(session_weather)
            car.init_tire_allocation("Free Practice")
            res = car.run_stint(track,"Free Practice",track.target_lap)
            res["best_set"] = f"L{res['best_lap_num']:02d}" if res["best_lap_num"] is not None else "-"
            if res["status"] == "Running":
                res["status"] = "OK"
            elif res["status"] == "Finished (Allocation Spent)":
                res["status"] = "ALLOC SPENT"
            else:
                res["status"] = "DNF"
            results.append(res)
        return print_leaderboard(f"Free Practice | Classification | {track.GP}",results)
    elif mode == "Qualifying":
        n_runs = REG.SPORT.QUALI_RUNS
        q_laps = REG.SPORT.QUALI_LAPS
        master_len = max(track.target_lap,n_runs*CAL.WEATHER.QUALI_WEATHER_SPAN_MULT)
        master_weather = generate_weather_seq(track,master_len)
        run_weathers = []
        for r in range(n_runs):
            start = 0 if n_runs == 1 else round(r*(master_len-q_laps)/(n_runs-1))
            run_weathers.append(master_weather[start:start+q_laps])
        standings = {}
        for car in cleared:
            car.init_tire_allocation("Qualifying")
            standings[car] = {
                "car": car,
                "driver": car.driver.name,
                "number": car.driver.number,
                "constructor": car.constructor,
                "best_lap_raw": None,
                "best_compound": None,
                "best_set": None,
                "laps": 0,
                "top_speed": 0,
                "retired": False,
                "status": "OK"
            }
        ordered = []
        for run_idx in range(1,n_runs+1):
            run_w = run_weathers[run_idx-1]
            wet_pct = round((sum(run_w)/len(run_w))*100)
            print(f"\n{'─'*w}")
            print(f"⏱️  Qualifying Session | Run {run_idx}/{n_runs} | {track.GP} | Avg. Track Wetness: %{wet_pct:02d}")
            print(f"{'─'*w}")
            for car in cleared:
                state = standings[car]
                if state["retired"]:
                    continue
                if run_idx > 1 and not car.garage_refresh():
                    print(car.status)
                    state["retired"] = True
                    state["status"] = f"DNF (R{run_idx})"
                    continue
                car.weather_seq = list(run_w)
                res = car.run_stint(track,"Qualifying",q_laps,run_tag=f"Run {run_idx}/{n_runs}")
                state["laps"] += res["laps"]
                state["top_speed"] = max(state["top_speed"],res["top_speed"])
                if res["best_lap_raw"] is not None and (state["best_lap_raw"] is None or res["best_lap_raw"] < state["best_lap_raw"]):
                    state["best_lap_raw"] = res["best_lap_raw"]
                    state["best_compound"] = res["best_compound"]
                    state["best_set"] = f"R{run_idx}-L{res['best_lap_num']:02d}"
                if res["status"].startswith("❌"):
                    state["retired"] = True
                    state["status"] = f"DNF (R{run_idx})"
                elif res["status"] == "Finished (Allocation Spent)":
                    state["retired"] = True
                    state["status"] = f"ALLOC (R{run_idx})"
            header = f"Qualifying | Final Starting Grid | {track.GP}" if run_idx == n_runs else f"Qualifying | Provisional Order (Run {run_idx}/{n_runs}) | {track.GP}"
            ordered = print_leaderboard(header,list(standings.values()))
        return ordered
    elif mode == "Race":
        engine = RaceEngine(cleared,track,laps=track.target_lap,live_interval=1)
        return engine.run_race()
    elif mode == "Weekend":
        await_session_clearance("Free Practice",track)
        run_session(cleared,track,"Free Practice",skip_scrutineering=True)
        q_cars = [c for c in cleared if prepare_car_for_next_session(c)]
        if len(q_cars) == 0:
            print("❌ No cars eligible to start Qualifying.")
            return []
        await_session_clearance("Qualifying",track)
        q_order = run_session(q_cars,track,"Qualifying",skip_scrutineering=True)
        r_cars = [r["car"] for r in q_order if prepare_car_for_next_session(r["car"])]
        if len(r_cars) == 0:
            print("❌ No cars eligible to start the Grand Prix.")
            return []
        await_session_clearance("Grand Prix",track)
        engine = RaceEngine(r_cars,track,laps=track.target_lap,live_interval=1)
        return engine.run_race()
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
class TeeLogger:
    def __init__(self,terminal,log_file):
        self.terminal = terminal
        self.log = log_file
    def write(self,message):
        self.terminal.write(message)
        self.log.write(message)
    def flush(self):
        self.terminal.flush()
        self.log.flush()
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
if __name__ == "__main__":
    try:
        INFO_MODES = ("Circuit Info","Competition Info","Grid Info")
        if LOG_OUTPUT and MODE not in INFO_MODES:
            os.makedirs("Logs",exist_ok=True)
            order_tag,venue_code = get_venue_tag(VENUE)
            log_path = os.path.join("Logs",f"{order_tag}. {venue_code}. {MODE}. {RUN_STAMP}.txt")
            with open(log_path,"w",encoding="utf-8") as log_file,redirect_stdout(TeeLogger(sys.stdout,log_file)):
                run_session(ENTRY_LIST,VENUE,MODE)
            print(f"📝 Full session log saved: {log_path}")
        else:
            run_session(ENTRY_LIST,VENUE,MODE)
    finally:
        cache_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),"__pycache__")
        shutil.rmtree(cache_dir,ignore_errors=True)