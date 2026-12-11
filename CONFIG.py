from dataclasses import dataclass


@dataclass(frozen=True)
class Physics:
    # Core Constants
    DT: float = 0.01
    GF: float = 9.81
    # Numerical Thresholds
    MIN_VELOCITY_SENSE: float = 0.001
    MAX_VELOCITY_SENSE: float = 0.01
    # Unit Conversions
    FIXED_VELOCITY_UNIT_CONVERSION_MULTIPLIER: float = 3.60
    FIXED_VELOCITY_TO_RPM_CONVERSION_MULTIPLIER: float = 60.00
    FIXED_WATT_TO_HP_CONVERSION_MULTIPLIER: float = 0.001341
    FIXED_METER_TO_KILOMETER_CONVERSION_MULTIPLIER: float = 1000.0
    FIXED_LITER_TO_CUBIC_METER_CONVERSION_MULTIPLIER: float = 1000.0
@dataclass(frozen=True)
class SportReg:
    # Session & Limits
    TITLE: str = "1976 CAS FWC Regulation Rulebook"
    SESSION_DISTANCE: float = 270.0
    QUALI_RUNS: int = 3
    QUALI_LAPS: int = 2
    PIT_LANE_SPEED: float = 70.0
    # Technical Bans & Safety Rules
    ABS_RULE: str = "STRICTLY PROHIBITED"
    ACTIVE_AERO_RULE: str = "PROHIBITED (All Aero Components Must Be Rigid)"
    COCKPIT_GEOMETRY_RULE: str = "Driver Shoulders Must Remain Inside Cockpit"
    DRIVER_PROTECTION_RULE: str = "Head Restraints MANDATORY"
    IMPACT_TESTING_RULE: str = "High-Strength Steel Wheel Tethers MANDATORY"
    LAUNCH_CONTROL_RULE: str = "STRICTLY PROHIBITED (Manual Clutch Release)"
    TRACTION_CONTROL_RULE: str = "STRICTLY PROHIBITED (Manual Throttle Only)"
    WHEEL_RETENTION_RULE: str = "Mandatory Frontal & Lateral CAS Crash Validation"
@dataclass(frozen=True)
class PersonnelReg:
    # Rating & Profile Rules
    CREW_RATING_RANGE: tuple = (49,99)
    DRIVER_RATING_RANGE: tuple = (49,99)
    BALANCE_PREF_OPTIONS: tuple = ("Understeer","Neutral","Oversteer")
    # Mass Rules
    MAX_DRIVER_MASS: float = 83.0
    COCKPIT_MASS: float = 100.0
@dataclass(frozen=True)
class ChassisReg:
    # Mass & Setup Limits
    MIN_DRY_WEIGHT: float = 570.0
    MAX_DRY_WEIGHT: float = 740.0
    MASS_RANGE: tuple = (237.0,327.0)
    WDF_RANGE: tuple = (0.4,0.6)
    MIN_SETUP: float = 0.97
    MAX_SETUP: float = 1.04
    # Geometry & Ride Height
    LENGTH_RANGE: tuple = (4.1,4.3)
    WIDTH_RANGE: tuple = (1.9,2.0)
    WHEELBASE_RANGE: tuple = (2.7,2.9)
    TRACK_WIDTH_RANGE: tuple = (1.6,1.7)
    TRACK_HEIGHT_RANGE: tuple = (0.9,1.0)
    FRH_RANGE: tuple = (0.034,0.043)
    RRH_RANGE: tuple = (0.043,0.054)
    COG_HEIGHT_OPTIONS: tuple = (0.231,0.237)
    SKID_BLOCK: float = 0.009
    # Suspension, Ratings & Damage States
    SPRING_RANGE: tuple = (230000.0,310000.0)
    RATING_RANGE: tuple = (49,99)
    RELIABILITY_RANGE: tuple = (49,99)
    FW_HEALTH_STATES: tuple = (100.0,49.0,0.0)
    WEEKEND_SPARE_WINGS: int = 3
@dataclass(frozen=True)
class EngineReg:
    # Homologated Specs
    DISPLACEMENT: float = 0.0036
    BANK_ANGLE_OPTIONS: tuple = (60.0,90.0)
    IDLE_RPM: float = 4000.0
    MAX_RPM: float = 12000.0
    MAX_TORQUE: float = 400.0
    THERMAL_EFF: float = 0.294
    # Legal Ranges
    MASS_RANGE: tuple = (140.0,200.0)
    MECH_EFF_RANGE: tuple = (0.76,0.99)
    RELIABILITY_RANGE: tuple = (49,99)
    # Technical Rules
    ASPIRATION_RULE: str = "Pure Internal Combustion Engine & No Turbo"
    CONFIG_RULE: str = "3.6L V12 (Naturally Aspirated)"
    ERS_RULE: str = "STRICTLY PROHIBITED. No Battery, KERS, Or MGU"
    OPERATION_RULE: str = "Unrestricted (Variable Fuel/Ignition Mapping)"
@dataclass(frozen=True)
class TransReg:
    # Architecture & Ratios
    GEAR_COUNT: int = 5
    FIRST_RATIO_RANGE: tuple = (4.3,6.7)
    LAST_RATIO_RANGE: tuple = (1.3,3.1)
    # Legal Ranges
    MASS_RANGE: tuple = (30.0,50.0)
    MECH_EFF_RANGE: tuple = (0.76,0.99)
    RELIABILITY_RANGE: tuple = (49,99)
@dataclass(frozen=True)
class FuelReg:
    # Suppliers & Properties
    SUPPLIER: str = "Shell"
    TANK_SUPPLIER: str = "CAS"
    DENSITY: float = 760.0
    ENERGY_DENSITY: float = 47600000.0
    # Tank Specs
    TANK_MASS: float = 10.0
    TANK_VOLUME: float = 170.0
    EMPTY_VOLUME: float = 0.0
    # Technical Rules
    FLOW_RATE_RULE: str = "UNRESTRICTED (No Flow Limiter Applied)"
    METERING_RULE: str = "High-octane Lead-based Racing Fuel"
    PRESSURE_RULE: str = "Mechanical Pump - RPM Dependent"
    REFUELING_RULE: str = "Strictly PROHIBITED During Track Sessions"
    SAMPLE_RULE: str = "Minimum 1.0L Scrutineering Sample"
    SPEC_RULE: str = "Open Mechanical Injection / Carburetion"
@dataclass(frozen=True)
class BrakeReg:
    # Homologated Hardware
    MATERIAL_RULE: str = "High-Grade Steel Alloy (Homologated Steel)"
    MASS: float = 5.4
    RADIUS: float = 0.17
    AREA: float = 0.0057
    BASE_PRESSURE_RATIO: float = 1.0
    MAX_LINE_PRESSURE: float = 4300000.0
    STEEL_SPECIFIC_HEAT: float = 490.0
    STEEL_MILESTONES: tuple = (170.0,230.0,540.0,760.0)
    # Legal Ranges
    FRONT_BIAS_RANGE: tuple = (0.43,0.54)
    FRICTION_RANGE: tuple = (0.34,0.43)
    COOLING_RANGE: tuple = (14.0,23.0)
    RELIABILITY_RANGE: tuple = (49,99)
@dataclass(frozen=True)
class TireReg:
    # Supplier & Compounds
    SUPPLIER: str = "Goodyear"
    DRY_SPEC: str = "Slick"
    DRY_LABELS: tuple = ("Soft","Hard")
    WET_SPEC: str = "Grooved"
    WET_LABELS: tuple = ("Intermediate","Wet")
    # Dimensions & Homologated Specs
    MASS: float = 7.85
    DIAMETER: float = 0.67
    RIM_RATIO: float = 0.37
    BASE_PRESSURE: float = 117000.0
    SOFT_SPECS: tuple = (1.176,0.0143,1.576,1.0,23)
    HARD_SPECS: tuple = (1.147,0.0137,1.567,0.76,57)
    INTER_SPECS: tuple = (0.876,0.0176,1.367,2.37,87)
    WET_SPECS: tuple = (0.767,0.0183,1.347,2.76,94)
    # Technical Rules
    ACTIVATION_RULE: str = "Kinetic Friction & Brake Heat Transfer Only"
    WARMING_RULE: str = "STRICTLY PROHIBITED (No Electric Blankets)"
    # Session Tire Allocations (Soft, Hard, Intermediate, Wet)
    FP_ALLOC: tuple = (2,2,2,1)
    QUALI_ALLOC: tuple = (3,0,2,2)
    RACE_ALLOC: tuple = (3,2,2,2)
@dataclass(frozen=True)
class SimCal:
    # Balance & Reference Baselines
    CLOSE_COMP: float = 0.76
    WET_CLOSE_COMP: float = 0.023
    LAP_TIME_REF: float = 119.0
    MIN_STR_SPEED: float = 99.97
    MAX_STR_SPEED: float = 343.0
    UNRESTRICTED_SPEED: float = 399.97
    VERT_G_REF_SPEED: float = 283.0
    # Radar & Solvers
    RADAR_SCAN_FREQ: int = 10
    RADAR_LOOKAHEAD: float = 400.00
    CORNER_LOOKAHEAD: float = 700.00
    CORNER_SEARCH_MIN: float = 1.0
    CORNER_SEARCH_ITERS: int = 20
    MIN_CORNER_RADIUS: float = 0.0999
    MIN_GRIP_G_SENSE: float = 0.0999
    KAMM_FLOOR: float = 0.049
    # Telemetry Buffers
    LOG_FREQ: int = 1
    LOG_LAP_BUFFER_SEC: int = 180
    LOG_ROW_PADDING: int = 1000
    MAX_FAST_LAT_G: float = 5.499
@dataclass(frozen=True)
class WeatherCal:
    # Wetness Levels & Divisors
    MEAN_DRY: float = 0.0
    MEAN_WET: float = 0.347
    MEAN_EXTREME_WET: float = 0.767
    DRY_THRESH_DIV: float = 3.979
    INIT_WET_DIV: float = 1.41
    TREND_DIV: float = 1.17
    # Sequence Generation
    GEN_MIN_LAPS: int = 7
    GEN_MAX_LAPS: int = 23
    MIN_WETTING: float = 0.00979
    MIN_DRYING: float = 0.03997
    WETTING_VOL_SCALE: float = 2.7
    DRYING_VOL_SCALE: float = 0.7
    QUALI_WEATHER_SPAN_MULT: int = 12
    # Ambient Thermal & Cooling
    BASE_AMBIENT_TEMP: float = 24.97
    TRACK_TEMP_SCALE: float = 9.997
    TRACK_HEAT_MULT: float = 1.999
    WIND_COOLING: float = 1.0
    WATER_COOLING: float = 4.999
@dataclass(frozen=True)
class AeroCal:
    # Downforce & Drag Scaling
    BASELINE_FLOOR: float = 0.700
    FW_RESISTANCE: float = 147.0
    RW_RESISTANCE: float = 147.0
    FLOOR_RESISTANCE: float = 31.0
    BW_RESISTANCE: float = 200.0
    BW_FRONT_CD: float = 0.237
    BW_REAR_CD: float = 0.107
    INDUCED_DRAG: float = 0.143
    # Rake & Aero Balance
    REF_RAKE: float = 0.7979
    RAKE_SENSE: float = 0.2499
    MIN_RAKE_EFF: float = 0.2999
    BAL_RAKE_SENSE: float = 0.0349
    BAL_WING_SENSE: float = 0.2999
    MIN_FRONT_SHARE: float = 0.1997
    MAX_FRONT_SHARE: float = 0.6797
    # Front Wing Damage Dependencies
    BROKEN_FW_EXP: float = 0.64
    RW_FW_DEP: float = 0.67
    FLOOR_FW_DEP: float = 0.57
    # Suspension Damping, Stall & Porpoising
    DAMPING_BASE: float = 0.34
    DAMPING_SCALE: float = 0.009797
    STALL_HEIGHT_BASE: float = 0.0143
    STALL_HEIGHT_SCALE: float = 9.9e-05
    PORP_CYCLE: float = 1.999
    PORP_STALL_BASE: float = 0.64
    PORP_STALL_AMP: float = 0.47
    PORP_SHOCK_AMP: float = 0.91
    PORP_SPATIAL_FREQ: float = 7.979
    PORP_DAMPING_FLOOR: float = 0.1
    # Automatic Track Setup
    SETUP_WET_SHIFT_MAX: float = 0.01
    SETUP_WET_SHIFT_SCALE: float = 0.02497
    SETUP_WING_CENTER: float = 1.0049
    SETUP_WING_SPAN: float = 0.02797
    SETUP_WT_WEIGHT: float = 0.7
    SETUP_MI_WEIGHT: float = 0.2979
    SETUP_ERR_SIGMA: float = 0.01397
    SETUP_ERR_CLIP: float = 0.02197
    SETUP_DRAG_EFF_SPAN: float = 0.01797
    SETUP_DF_EFF_SPAN: float = 0.01797
    # Automatic Track Suspension
    SUSP_FRH_CENTER: float = 0.0364
    SUSP_RRH_CENTER: float = 0.0494
    SUSP_SPRING_CENTER: float = 276000.0
    SUSP_RH_SPAN: float = 0.00197
    SUSP_RH_WET_MAX: float = 0.00149
    SUSP_RH_WET_SCALE: float = 0.004
    SUSP_RAKE_PREF_SHIFT: float = 0.00059
    SUSP_GE_RAKE_SPAN: float = 0.00119
    SUSP_GE_WEIGHT: float = 0.5979
    SUSP_CR_WEIGHT: float = 0.4
    SUSP_RH_ERR_SIGMA: float = 0.00149
    SUSP_RH_ERR_CLIP: float = 0.00249
    SUSP_SPRING_SPAN: float = 14990.0
    SUSP_SPRING_WET_MAX: float = 11990.0
    SUSP_SPRING_WET_SCALE: float = 24970.0
    SUSP_SP_CR_WEIGHT: float = 0.5497
    SUSP_SP_MI_WEIGHT: float = 0.4497
    SUSP_SPRING_ERR_SIGMA: float = 8790.0
    SUSP_SPRING_ERR_CLIP: float = 13970.0
    # Track Aero Index
    TRACK_FAST_STR_M: float = 649.7
    TRACK_DEG_REF: float = 230.0
    TRACK_DEG_SPAN: float = 159.7
    TRACK_FAST_FRAC_REF: float = 0.2979
    TRACK_FAST_FRAC_WEIGHT: float = 1.4
@dataclass(frozen=True)
class PowertrainCal:
    # Engine Torque Curve & Wear Loss
    PEAK_RPM_STEP: int = 40
    TQ_PEAK_RPM_MULT: float = 0.87
    TQ_BASE_MULT: float = 1.37
    TQ_QUAD_MULT: float = 0.23
    TQ_DROP_RATE: float = 0.23
    TQ_DROP_EXP: float = 1.49
    ENG_LOSS_BASE: float = 0.97
    ENG_LOSS_SCALE: float = 44.97
    # Drivetrain & Shifting
    DRIVETRAIN_INERTIA: float = 0.0037
    CLUTCH_QUALITY: float = 34.0
    SHIFT_PENALTY_BASE: float = 1.04
    UPSHIFT_DUR: float = 0.34
    DOWNSHIFT_DUR: float = 0.67
    # Gearbox Ratio Optimization
    FINAL_DRIVE_BASE: float = 2.57
    FINAL_DRIVE_STEP: float = 0.2
    GEAR_RATIO_EXP: float = 0.7
    TARGET_RPM_MULT: float = 0.94
    FIRST_GEAR_SPEED: float = 61.0
    TOP_SPEED_BASE: float = 78.0
    FINAL_DRIVE_SPEED_MULT: float = 20.00
    # Automatic Track Gearbox
    GEAR_WET_SHIFT_MAX: float = 0.02978
    GEAR_WET_SHIFT_SCALE: float = 0.07497
    GEAR_MI_WEIGHT: float = 0.6497
    GEAR_RA_WEIGHT: float = 0.3497
    GEAR_ERR_SIGMA: float = 0.023
    GEAR_ERR_CLIP: float = 0.03497
    GEAR_CONFIG_THRESH: float = 0.07
@dataclass(frozen=True)
class BrakeCal:
    # Base Thermal & Cooling
    PREHEAT_TEMP: float = 140.0
    AVG_BRAKING_G: float = 2.0
    HEAT_GEN: float = 1.11
    CONVECTIVE_COOLING: float = 0.27
    # Thermal Friction Curve
    STAGE1_BASE: float = 0.64
    STAGE1_SLOPE: float = 0.34
    STAGE2_BASE: float = 1.0
    STAGE2_SLOPE: float = 0.11
    STAGE3_BASE: float = 1.11
    STAGE3_SLOPE: float = 0.04
    STAGE4_BASE: float = 1.04
    STAGE4_SLOPE: float = 0.54
    FADE_BASE: float = 0.49
    FADE_SLOPE: float = 0.31
    FADE_FLOOR: float = 0.2979
    # Wear Loss & Distance Estimation
    WEAR_LOSS_BASE: float = 0.94
    WEAR_LOSS_SCALE: float = 49.7
    DECEL_THRESH: float = -0.1
    DIST_ACCEL_G_FLOOR: float = 0.497
    DIST_MID_HEAT: float = 0.4
    DIST_END_HEAT: float = 0.749
@dataclass(frozen=True)
class TireCal:
    # Thermal Windows & Heating/Cooling
    PREHEAT: float = -40.0
    MIN_HEAT: float = -40.0
    MAX_HEAT: float = 100.0
    MIN_WORK_BOUND: float = 49.99
    OPT_WINDOW: tuple = (70.0,80.0)
    MAX_WORK_BOUND: float = 87.0
    THERMAL_VAR_PEN: float = 0.000499
    THERMAL_MIN_MULT: float = 0.9
    DYN_HEAT_MULT: float = 1.04
    BRAKE_HEAT_THRESH: float = 0.1
    BRAKE_HEAT_GEN: float = 2.979
    COOL_TARGET: float = 64.0
    CORNER_HEAT_GEN: float = 1.479
    AMBIENT_COOLING: float = 3.979
    OFFTRACK_COOL_MULT: float = 1.479
    LOW_TEMP_COOL: float = 0.1
    HIGH_TEMP_COOL: float = 0.0249
    WET_DRAINAGE: float = 2.979
    SLICK_DRAINAGE_MULT: float = 1.979
    # Wear Mechanics
    WEAR_RATE_DIV: float = 1000000.0
    WEAR_MULT: float = 0.97
    WEAR_PEN_EXP: float = 1.67
    WEAR_PEN_SCALE: float = 0.2499
    WEAR_CLIFF_START: float = 0.49
    WEAR_PRE_CLIFF_SLOPE: float = 0.027
    LOAD_EXP: float = 1.499
    SLIP_BASE: float = 0.1999
    SLIP_THROTTLE: float = 0.4999
    SLIP_BRAKE: float = 4.0
    BRAKE_HEAT_BASE: float = 0.7
    SURFACE_FLOOR: float = 0.4999
    SURFACE_SCALE: float = 0.34
    SLICK_WET_WEAR_MIN: float = 0.2979
    INTER_DRY_WEAR: float = 10.7
    WET_DRY_WEAR: float = 12.3
    # Wet Grip Curves
    SLICK_WET_EXP: float = 1.23
    SLICK_WET_SCALE: float = 6.49
    SLICK_WET_GRIP_MIN: float = 0.1499
    INTER_DRY_GRIP: float = 0.83
    INTER_GRIP_MIN: float = 0.4999
    WET_DRY_GRIP: float = 0.6999
    WET_VAR_SCALE: float = 0.4999
    WET_GRIP_MIN: float = 0.5999
    # Traction & Pacejka Model
    KINETIC_FLOOR: float = 0.87
    KINETIC_RANGE: float = 0.11
    PACEJKA_B: float = 9.4
    PACEJKA_C: float = 1.4
    PACEJKA_E: float = -0.76
    PACEJKA_FZ0: float = 1676.7
    PACEJKA_DFZ: float = -0.07
    PACEJKA_LOAD_MIN: float = 0.76
    PACEJKA_SLIP_DIV: float = 0.14
    PACEJKA_LAT_G_MIN: float = 0.04
    PACEJKA_REF_MU: float = 1.549
    PACEJKA_MU_MIN: float = 0.149
@dataclass(frozen=True)
class WearCal:
    # Component Degradation
    DEG_RATE_DIV: float = 100000.0
    ENGINE_MULT: float = 534.0
    RPM_STRESS_EXP: float = 2.3
    TRANS_MULT: float = 3434.0
    BRAKE_THRESH: float = 0.00999
    BRAKE_MULT: float = 5400.0
    BRAKE_KINETIC_EXP: float = 1.4
    BRAKE_THERMAL_EXP: float = 1.999
    # Mechanical DNF & Punctures
    DNF_BASE_PROB: float = 0.00434
    DNF_WEAR_MULT: float = 0.0817
    DNF_PROB_DIV: float = 11.97
    CHASSIS_DNF_SCALE: float = 49.97
    COMP_DNF_SCALE: float = 59.97
    COMP_DNF_EXP: float = 1.999
    PUNCTURE_THRESH: float = 57.0
    PUNCTURE_EXP: float = 14.99
    PUNCTURE_MULT: float = 0.519
@dataclass(frozen=True)
class DriverCal:
    # Pace & Driving Style Profiles
    MIN_PACE_EFF: float = 0.947
    SHIFTING_MULTS: tuple = (0.9934,1.0,1.0094)
    SMOOTHNESS_MULTS: tuple = (2.67,2.23,1.76)
    TRACTION_MULTS: tuple = (1.76,2.23,2.67)
    TRACTION_DIV: float = 9.997
    ENTRY_AGG_MULTS: tuple = (0.214,0.230,0.247)
    ENTRY_TOL_MULTS: tuple = (1.60,1.70,1.90)
    BRAKE_AGG_MULTS: tuple = (0.0647,0.0670,0.0700)
    EXIT_AGG_MULTS: tuple = (0.1427,0.1470,0.1494)
    THROTTLE_AGG_MULTS: tuple = (0.501,0.540,0.587)
    APEX_RATIO: float = 0.4999
    TRAIL_BRAKE_MAX: float = 0.547
    TRAIL_BRAKE_EXP: float = 0.767
    # Fatigue & Stamina
    FATIGUE_MULT_MIN: float = 0.7
    FATIGUE_MULT_MAX: float = 1.49
    FATIGUE_BASE_RATE: float = 0.00017
    FATIGUE_NECK_G: float = 1.49
    FATIGUE_VERT_G: float = 1.14
    FATIGUE_PORP_WEIGHT: float = 2.49
    FATIGUE_PACE_PEN: float = 0.034
    # Grip Perception & Confidence
    PERCEPTION_MIN: float = 0.0083
    PERCEPTION_MAX: float = 0.04
    CONF_MIN: float = -0.11
    CONF_MAX: float = 0.11
    CONF_PACE_SCALE: float = 0.11
    CONF_CLEAN_GAIN: float = 0.0176
    CONF_REBOUND_RATE: float = 0.23
    CONF_MISTAKE_DROP: float = 0.0049
    CONF_SHIFT_DROP: float = 0.0057
    CONF_LOCKUP_DROP: float = 0.009
    CONF_OVERSTEER_DROP: float = 0.014
    CONF_OFFTRACK_DROP: float = 0.023
    CONF_OVERTAKE_GAIN: float = 0.014
    CONF_OVERTAKEN_DROP: float = 0.004
    CONF_DEFEND_GAIN: float = 0.00599
    CONF_MINOR_MAX: int = 2
    CONF_MINOR_RECOV_MULT: float = 0.4999
    CONF_MAJOR_PEN_MIN: int = 2
    # Handling Balance Preference
    BAL_PREF_TARGETS: tuple = (-0.1197,0.0,0.1197)
    BAL_COMFORT_ZONE: float = 0.029
    BAL_ADAPT_SHIELD: float = 0.7
    BAL_PERCEP_PEN: float = 1.7
    BAL_PACE_SENSE: float = 0.057
    BAL_PACE_MAX_PEN: float = 0.01
    BAL_ERROR_SCALE: float = 1.7
    BAL_OVERSTEER_SCALE: float = 4.97
@dataclass(frozen=True)
class MistakeCal:
    # Braking Variance & Concentration Lapses
    BRAKE_SIGMA_BASE: float = 0.414
    BRAKE_SIGMA_CONS: float = 3.67
    BRAKE_SIGMA_FAT: float = 4.14
    BRAKE_AGG_BIAS: float = 1.094
    BRAKE_CONS_DAMP: float = 0.76
    BRAKE_SIGMA_CLIP: float = 2.49
    LAPSE_BASE_PROB: float = 2.83e-04
    LAPSE_CONS_W: float = 2.979
    LAPSE_AGG_W: float = 0.78
    LAPSE_FAT_W: float = 2.979
    LAPSE_ERROR_RANGE: tuple = (5.49,9.49)
    # Lockups
    LOCKUP_MIN_DV: float = 34.97
    LOCKUP_BASE_PROB: float = 0.002301
    LOCKUP_RISK_OFFSET: float = 0.349
    LOCKUP_CONS_W: float = 2.479
    LOCKUP_AGG_W: float = 0.5979
    LOCKUP_FAT_W: float = 1.979
    LOCKUP_COLD_WET_W: float = 1.0
    LOCKUP_DUR: float = 0.43
    LOCKUP_BRAKE_EFF: float = 0.71
    LOCKUP_WEAR: float = 0.04
    LOCKUP_HEAT: float = 2.979
    # Missed Shifts
    SHIFT_BASE_PROB: float = 1.41e-04
    SHIFT_CONS_W: float = 2.979
    SHIFT_FAT_W: float = 3.979
    SHIFT_DELAY_RANGE: tuple = (0.4,0.7)
    SHIFT_TRANS_DMG: float = 1.78
    SHIFT_ENG_DMG: float = 1.979
    # Corner Overspeed, Off-Track & Crashes
    MIN_RECOVERY_SPEED: float = 29.97
    SPEED_DENOM_FLOOR: float = 70.00
    APEX_MISS_THRESH: float = 0.0799
    APEX_SPEED_PEN: float = 0.919
    OFFTRACK_THRESH: float = 0.1799
    OFFTRACK_DUR_RANGE: tuple = (1.119,2.497)
    OFFTRACK_BRAKE_DRAG: float = 0.749
    OFFTRACK_PATH_MULT: float = 0.449
    OFFTRACK_WEAR: float = 0.07
    OFFTRACK_WET_WEAR: float = 0.01
    CRASH_THRESH: float = 0.2749
    CRASH_BASE_PROB: float = 0.2749
    CRASH_OVERSPEED_SCALE: float = 1.0914
    CRASH_MAX_PROB: float = 0.5767
    CLIP_WING_PROB: float = 0.4376
    # Exit Oversteer Snaps
    OS_TRACTION_CEIL: float = 0.949
    OS_THROTTLE_RATIO: float = 0.919
    OS_EXCESS_W: float = 1.49
    OS_FORCE_EXCESS: float = 0.119
    OS_BASE_PROB: float = 0.004
    OS_CONS_W: float = 2.979
    OS_AGG_W: float = 1.49
    OS_FAT_W: float = 2.497
    OS_COLD_BONUS: float = 0.0119
    OS_CAL_SCALE: float = 0.5717
    OS_DUR_RANGE: tuple = (0.349,0.649)
    OS_WEAR: float = 0.04
    OS_HEAT: float = 4.979
@dataclass(frozen=True)
class MismatchCal:
    # Driver Caution & Visual Adaptation
    VISUAL_SNAP_BASE: float = 0.78
    VISUAL_SNAP_ADAPT: float = 0.14
    EARLY_BRAKE_M: float = 7.97
    BRAKE_MARGIN: float = 0.449
    CORNER_CAUTION: float = 0.119
    THROTTLE_CAUTION: float = 0.178
    LAPSE_DAMPING: float = 0.6999
    # Compound Severity Curves
    INTER_DRY_MAX: float = 0.2499
    INTER_WET_BASE: float = 0.1999
    INTER_WET_SCALE: float = 0.6499
    INTER_WET_SPAN: float = 0.2499
    MAX_INTER_WET: float = 0.8499
    WET_DRY_BASE: float = 0.1499
    WET_DRY_SCALE: float = 0.2999
@dataclass(frozen=True)
class ModeCal:
    # Engine & Chassis Mode Multipliers (Attack / Standard / Conserve)
    PACE: tuple = (1.009,1.0,0.991)
    SHIFT_RPM: tuple = (1.009,1.0,0.991)
    BRAKE_BIAS_M: tuple = (0.0,0.0,1.4)
    RISK: tuple = (1.009,1.0,0.991)
    ENGINE_WEAR: tuple = (1.17,1.0,0.83)
    TIRE_WEAR: tuple = (1.1,1.0,0.9)
    TIRE_HEAT: tuple = (1.1,1.0,0.9)
    FATIGUE: tuple = (1.23,1.0,0.77)
@dataclass(frozen=True)
class PitCal:
    # Stop Timing & Errors
    STOP_TIME_AVG: float = 14.00
    WING_TIME_AVG: float = 11.00
    DISCIPLINE_DIV: float = 2.0
    RNG_VAR_DIV: float = 4.0
    MAX_ERR_PROB: float = 0.643
    ERR_PENALTY_RANGE: tuple = (2.3,17.6)
    FW_PIT_THRESH: float = 49.97
    PERCEPTION_SNAP: float = 0.83
    # Pit Lane Limiter
    FALLBACK_LANE_LEN: float = 400.0
    LIMITER_HARD_MARGIN: float = 20.0
    LIMITER_TOL: float = 0.4979
    LIMITER_BRAKE: float = 0.3979
    LIMITER_ACCEL: float = 0.29
    LIMITER_CRUISE: float = 0.1197
    DOUBLE_STACK_THRESH: float = 0.0499
@dataclass(frozen=True)
class StrategyCal:
    # Weather Triggers & Lookahead
    WEATHER_LOOKAHEAD: int = 3
    WET_WAIVER_THRESH: float = 0.00999
    LETHAL_DRY_MULT: float = 0.87
    LETHAL_INTER_MIN: float = 0.14
    LETHAL_INTER_MAX: float = 0.97
    LETHAL_WET_MIN: float = 0.6999
    # Stint & Wear Thresholds
    MIN_STINT_LAPS: int = 5
    MIN_STINT_FRAC: float = 0.219
    MIN_PLAN_MAX_WEAR: float = 0.4797
    MAX_SAFE_WEAR: float = 0.67
    FINISH_MAX_WEAR: float = 0.76
    FINISH_WEAR_BOUNDS: tuple = (0.64,0.87)
    PLAN_WEAR_BUFFER: float = 0.03997
    PLAN_BIAS_SCALE: float = 0.749
    # Pace & Pit Loss Estimation
    PIT_REF_SPEED: float = 209.97
    OUTLAP_LOSS: float = 4.497
    SAME_STOP_MARGIN: float = 0.049
    EXTRA_STOP_MARGIN: float = 1.97
    GRIP_TIME_SENSE: float = 0.14
    HARD_WEAR_CORR: float = 1.078
    # Pitwall Human Error & Gambles
    CLIFF_BIAS_SIGMA: float = 0.061
    CLIFF_BIAS_BOUNDS: tuple = (-0.101,0.078)
    HESIT_EXP: float = 1.249
    MAX_HESIT_PROB: float = 0.449
    DELAY_LAPS_RANGE: tuple = (1,3)
    EARLY_WINDOW: int = 3
    MAX_EARLY_PROB: float = 0.167
    # Live Sampling & Fallbacks
    LAP_SAMPLE_WIN: int = 6
    WEAR_SAMPLE_WIN: int = 8
    MIN_WEAR_SAMPLE: float = 0.000999
    FALLBACK_SOFT_PER_KM: float = 0.00549
    FALLBACK_SOFT_RANGE: tuple = (0.0119,0.0549)
    MIN_WPL_FLOORS: tuple = (0.004,0.003,0.002,0.001)
    LATE_STINT_HOLD_LAPS: int = 9
    LATE_STINT_MAX_WEAR: float = 0.837
    START_DRY_GAMBLE_MULT: float = 0.7999
    START_WET_GAMBLE_MULT: float = 1.249
@dataclass(frozen=True)
class FuelCal:
    # Pre-Session Calibration Run
    CAL_START_GEAR: int = 3
    CAL_START_SPEED: float = 149.9
    CAL_ENG_HEALTH: float = 83.0
    CAL_TIRE_WEAR: float = 0.4497
    CAL_QUALI_VOL: float = 0.00597
    CAL_QUALI_MEAS_MULT: float = 1.979
    CAL_RACE_VOL: float = 0.04497
    CAL_MEAS_VOL: float = 0.0497
    # Margins & Lift-and-Coast
    QUALI_MARGIN_L: float = 2.3
    MIN_RACE_MARGIN_L: float = 1.499
    RACE_MARGIN_L: float = 2.7
    RESERVE_BUFFER: float = 0.00119
    LICO_MIN_LAP: int = 2
    LICO_SEV_MULT: float = 3.999
    LICO_TIME_MULT: float = 2.999
@dataclass(frozen=True)
class RaceCal:
    # Grid & Standing Start
    GRID_SPACING_M: float = 7.8
    LAUNCH_REACTION_RANGE: tuple = (0.176,0.423)
    LAUNCH_WHEELSPIN_PROB: float = 0.14
    LAUNCH_WHEELSPIN_DUR: float = 0.549
    LAUNCH_WHEELSPIN_THROTTLE: float = 0.549
    START_CLEAN_ZONE_M: float = 379.7
    # Slipstream & Dirty Air
    SLIPSTREAM_MIN_DIST: float = 4.97
    SLIPSTREAM_MAX_DIST: float = 49.7
    SLIPSTREAM_MAX_DRAG_RED: float = 0.055
    DIRTY_AIR_MIN_DIST: float = 4.97
    DIRTY_AIR_MAX_DIST: float = 44.7
    DIRTY_AIR_MAX_DF_LOSS: float = 0.3497
    DIRTY_AIR_WEAR_PENALTY: float = 0.119
    DIRTY_AIR_HEAT_BONUS: float = 0.097
    # Traffic, Combat, Battle Losses & Blue Flags
    MIN_FOLLOW_GAP_M: float = 5.97
    BLOCK_TRIGGER_DIST_M: float = 8.49
    OVERTAKE_ZONE_DIST_M: float = 14.49
    OVERTAKE_MIN_STRAIGHT_M: float = 200.0
    OVERTAKE_MIN_CORNER_M: float = 70.0
    OVERTAKE_MIN_SPEED_DIFF: float = 4.97
    OVERTAKE_CONSERVE_DV: float = 14.97
    OVERTAKE_BASE_PROB: float = 0.0249
    OVERTAKE_SPEED_SCALE: float = 0.01
    OVERTAKE_CORNER_PENALTY: float = 0.14
    OVERTAKE_COOLDOWN_S: float = 9.79
    PAIR_OVERTAKE_COOLDOWN_S: float = 64.97
    OVERTAKE_PASS_MARGIN_M: float = 4.78
    # Asymmetric Wheel-to-Wheel Time Loss
    BATTLE_PASSER_DUR: float = 0.849
    BATTLE_PASSER_MULT: float = 0.983
    BATTLE_OVERTAKEN_DUR: float = 1.099
    BATTLE_OVERTAKEN_MULT: float = 0.976
    BATTLE_DEFENDER_DUR: float = 0.979
    BATTLE_DEFENDER_MULT: float = 0.983
    BATTLE_BLOCKED_DUR: float = 1.349
    BATTLE_BLOCKED_MULT: float = 0.97
    # Contacts & Stewards
    WING_CLIP_BASE_PROB: float = 0.0011
    CRASH_CONTACT_BASE_PROB: float = 0.0021
    DUEL_RISK_MULT: float = 1.479
    BLUE_FLAG_DIST_M: float = 25.00
    BLUE_FLAG_YIELD_MULT: float = 0.919
    BLUE_FLAG_COOLDOWN_S: float = 25.00
    # Dynamic Pitwall Modes & Safety Car
    MODE_ATTACK_GAP_S: float = 2.3
    MODE_CHASE_GAP_S: float = 4.3
    MODE_DEFEND_GAP_S: float = 1.7
    MODE_CONSERVE_GAP_S: float = 27.6
    MODE_CONSERVE_ENG_HEALTH: float = 27.00
    MODE_CRITICAL_ENG_HEALTH: float = 11.97
    SC_DEPLOY_PROB_CRASH: float = 0.71
    SC_DEPLOY_PROB_MECH: float = 0.2197
    SC_DURATION_LAPS_RANGE: tuple = (3,4)
    SC_TARGET_SPEED: float = 114.0
    SC_BUNCH_GAP_M: float = 15.97
    SC_CATCHUP_DIST_M: float = 99.7
    SC_MERGE_DIST_M: float = 29.97
    SC_PIT_MIN_WEAR: float = 0.2797
    # Used Tire Reuse Floor
    MIN_REUSABLE_TIRE_LIFE: float = 0.23
    # Interaction Radar, Traffic & Organic Pass Tracking
    INTERACT_MAX_DIST_M: float = 59.78
    TRAFFIC_MIN_SPEED: float = 25.0
    TRAFFIC_HOLD_DV: float = 0.979
    BACKMARKER_SLOW_DV: float = 1.49
    FOLLOW_SLOW_DV: float = 3.49
    MIN_PHYSICAL_GAP_M: float = 4.49
    BLOCK_SPEED_MARGIN: float = 0.49
    ORGANIC_PASS_LAP_FRAC: float = 0.0149
    ORGANIC_PASS_COOLDOWN_S: float = 94.0
    # Combat Skill, Mode Modifiers & Contact Risk
    OVERTAKE_TOW_BONUS_DV: float = 3.131
    OVERTAKE_TOW_DRAG_THRESH: float = 0.967
    OVERTAKE_CORNER_EXTRA_DV: float = 5.497
    OVERTAKE_SAFE_BRAKE_MARGIN_M: float = 44.9
    COMBAT_PRIMARY_W: float = 0.649
    COMBAT_SECONDARY_W: float = 0.25
    COMBAT_ATK_CONF_W: float = 0.9797
    COMBAT_DEF_CONF_W: float = 0.49
    OVERTAKE_ATK_MODE_BASE: float = 0.0597
    OVERTAKE_ATK_MODE_SCALE: float = 0.0797
    OVERTAKE_DEF_CONSERVE_BONUS: float = 0.25
    OVERTAKE_DEF_MODE_BASE: float = 0.14
    OVERTAKE_DEF_MODE_SCALE: float = 0.14
    OVERTAKE_COMPROMISED_BONUS: float = 0.14
    OVERTAKE_SKILL_DIFF_SCALE: float = 0.2397
    OVERTAKE_PROB_BOUNDS: tuple = (0.02,0.57)
    DUEL_LOW_RISK_MULT: float = 0.4497
    CRAFT_SHIELD_BASE: float = 1.14
    CRAFT_SHIELD_SCALE: float = 0.29
    CONTACT_AGG_BASE: float = 0.64
    CONTACT_AGG_SCALE: float = 0.76
    CONTACT_CORNER_MULT: float = 1.349
    CONTACT_STRAIGHT_MULT: float = 0.7979
    CRASH_ATTACKER_VICTIM_PROB: float = 0.5497
    OVERTAKEN_MIN_SPEED: float = 34.97
    OVERTAKEN_SPEED_DROP: float = 1.78
    OVERTAKEN_COOLDOWN_MULT: float = 1.4
    DEFEND_PAIR_COOLDOWN_REFUND: float = 0.67
    DEFEND_BLOCK_DV: float = 1.78
    BLUE_FLAG_YIELD_DUR: float = 0.979
    # Stewards Adjudication
    STEWARD_CRASH_FAULT_PROBS: tuple = (0.45,0.35,0.23)
    STEWARD_CORNER_FAULT_BONUS: float = 0.0799
    STEWARD_CRASH_FAULT_MAX: float = 0.57
    STEWARD_CRASH_PENS: tuple = (10,15,20)
    STEWARD_CRASH_PEN_WEIGHTS: tuple = (0.50,0.35,0.15)
    STEWARD_CLIP_FAULT_PROBS: tuple = (0.32,0.17)
    STEWARD_CLIP_PENS: tuple = (5,10)
    STEWARD_CLIP_PEN_WEIGHTS: tuple = (0.72,0.28)
    # Dynamic Mode Thresholds & Reference Floors
    REF_SPEED_FLOOR_MS: float = 25.00
    REF_LAP_FLOOR_S: float = 40.00
    MODE_PODIUM_CHASE_GAP_S: float = 2.979
    MODE_PODIUM_FIGHT_GAP_S: float = 2.479
    MODE_LATE_PUSH_LAPS: int = 5
    MODE_LATE_PUSH_GAP_S: float = 2.197
    MODE_BATTLE_MIN_LAP: int = 2
    MODE_ATTACK_MAX_WEAR: float = 0.6797
    MODE_DEFEND_MAX_WEAR: float = 0.6978
    MODE_OUTLAP_STINT_AGE: int = 2
    MODE_OUTLAP_GAP_S: float = 27.97
    MODE_OUTLAP_MIN_ENG: float = 31.97
    MODE_CHASE_MIN_LAP: int = 3
    MODE_CHASE_MAX_WEAR: float = 0.6197
    MODE_CHASE_MIN_ENG: float = 34.97
    MODE_NURSE_MIN_WEAR: float = 0.6797
    MODE_NURSE_CLEAR_GAP_S: float = 3.979
    MODE_CRUISE_MIN_LAP: int = 10
    MODE_CRUISE_FINAL_LAPS: int = 8
    MODE_CRUISE_FULL_WEAR: float = 0.5797
    MODE_CRUISE_FULL_ENG: float = 40.0
    # Safety Car Bunching & Cutoff
    SC_CUTOFF_LAPS: int = 2
    SC_SAME_LAP_FRAC: float = 0.8497
    SC_CLOSE_GAP_M: float = 119.7
    SC_BUNCHED_RATIO: float = 0.7979
    SC_MIN_SPEED: float = 40.00
    SC_BUNCH_SLOW_DV: float = 4.97
    SC_CATCHUP_SPEED_ADD: float = 44.97
    # Standing Start, Speed Cap & SC Pit Cutoff
    LAUNCH_REACTION_JITTER: float = 0.04
    LAUNCH_REACTION_MIN: float = 0.0797
    LAUNCH_WHEELSPIN_BASE: float = 1.349
    LAUNCH_WHEELSPIN_CONS_SCALE: float = 0.7
    SPEED_CAP_HARD_DV: float = 7.97
    SPEED_CAP_HARD_BRAKE: float = 0.5497
    SPEED_CAP_SOFT_DV: float = 0.9999
    SPEED_CAP_SOFT_BRAKE: float = 0.1797
    SPEED_CAP_CRUISE_THROTTLE: float = 0.2197
    SC_PIT_MIN_REM_LAPS: int = 3
    VICTIM_SHIELD_S: float = 4.497
@dataclass(frozen=True)
class Regulations:
    SPORT: SportReg = SportReg()
    PERSONNEL: PersonnelReg = PersonnelReg()
    CHASSIS: ChassisReg = ChassisReg()
    ENGINE: EngineReg = EngineReg()
    TRANS: TransReg = TransReg()
    FUEL: FuelReg = FuelReg()
    BRAKE: BrakeReg = BrakeReg()
    TIRE: TireReg = TireReg()
@dataclass(frozen=True)
class Calibration:
    SIM: SimCal = SimCal()
    WEATHER: WeatherCal = WeatherCal()
    AERO: AeroCal = AeroCal()
    POWERTRAIN: PowertrainCal = PowertrainCal()
    BRAKE: BrakeCal = BrakeCal()
    TIRE: TireCal = TireCal()
    WEAR: WearCal = WearCal()
    DRIVER: DriverCal = DriverCal()
    MISTAKE: MistakeCal = MistakeCal()
    MISMATCH: MismatchCal = MismatchCal()
    MODE: ModeCal = ModeCal()
    PIT: PitCal = PitCal()
    STRATEGY: StrategyCal = StrategyCal()
    FUEL: FuelCal = FuelCal()
    RACE: RaceCal = RaceCal()

PHY = Physics()
REG = Regulations()
CAL = Calibration()