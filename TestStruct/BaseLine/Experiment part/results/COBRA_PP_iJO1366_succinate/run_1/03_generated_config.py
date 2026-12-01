"""
Phenotype Prediction Analysis Template Configuration
This file contains all configurable slots for the Phenotype Prediction analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Phenotype Prediction template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.

OPTIMIZED VERSION - Following FBA/Gene Knockout optimization pattern
"""

# =============================================================================
# CARBON SOURCE SPECIFICATION (PRIMARY PARAMETER)
# =============================================================================

# SLOT: Carbon source to test
# Purpose: Specifies the carbon source for phenotype prediction
# Format: Exchange reaction ID string (e.g., "EX_fru_e")
# Impact: This is the PRIMARY parameter - determines which carbon source to test
# Example: "EX_fru_e" for fructose, "EX_gal_e" for galactose
CARBON_SOURCE_EXCHANGE = "EX_succ_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source
# Format: Positive number (mmol/gDW/h)
# Impact: Limits carbon availability
# Range: Typically 10.0 (standard FBA) to 20.0 (high)
# Default: 10.0 (standard uptake rate for realistic growth prediction)
# Example: 10.0 for standard phenotype prediction
# Note: Do NOT use 1000.0 "unlimited" - causes unrealistic high growth rates
CARBON_UPTAKE_RATE = 10.0  # Provided uptake constraint: EX_succ_e: -10.0 => use positive 10.0

# =============================================================================
# OXYGEN CONFIGURATION
# =============================================================================

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
# Impact: Determines oxygen exchange bounds and metabolic pathways
# Example: "aerobic" for aerobic growth testing
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen (if aerobic)
# Format: Positive number (mmol/gDW/h)
# Impact: Limits oxygen availability in aerobic conditions
# Range: Typically 20.0 or 1000.0 (unlimited)
# Example: 20.0 for standard aerobic, 1000.0 for unlimited
OXYGEN_UPTAKE_RATE = 20.0

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Format: String: "minimal", "rich", or "custom"
# Impact: Determines which nutrients are available
# Example: "minimal" for minimal medium growth testing
MEDIUM_TYPE = "minimal"

# SLOT: Nitrogen source
# Purpose: Specifies the nitrogen source
# Format: String: "ammonia", "nitrate", etc.
# Impact: Determines nitrogen nutrient availability
# Example: "ammonia" for standard minimal medium
NITROGEN_SOURCE = "ammonia"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions to make available
# Format: List of exchange reaction IDs
# Impact: These exchanges set to unlimited uptake (-1000)
# Note: Essential inorganic nutrients for minimal medium
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# Purpose: Whether to block other carbon sources for single carbon source testing
# Format: Boolean (True/False)
# Impact: True ensures single carbon source, False allows multiple
# Example: True for phenotype testing on specific carbon source
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# GROWTH THRESHOLD
# =============================================================================

# SLOT: Growth threshold
# Purpose: Minimum growth rate to classify as "can grow"
# Format: Positive number (h⁻¹)
# Impact: Determines boundary between growth and no-growth classification
# Range: Typically 0.001 to 0.1 h⁻¹
# Standard: 0.01 h⁻¹ (Biolog phenotype testing)
# Example: 0.01 for standard classification
GROWTH_THRESHOLD = 0.01

# =============================================================================
# GENE KNOCKOUT CONFIGURATION (NEW)
# =============================================================================

# SLOT: Gene knockout list
# Purpose: List of genes to knock out for phenotype prediction
# Format: List of gene IDs (e.g., ["b2278", "b1276"])
# Impact: These genes will be deleted from the model before FBA
# Example: ["YBL047C"] for yeast, ["b0001"] for E. coli
# Note: Empty list [] means no gene knockouts (wildtype)
GENE_KNOCKOUT_LIST = []

# =============================================================================
# NUTRIENT AVAILABILITY CONFIGURATION (NEW)
# =============================================================================

# SLOT: Specific nutrients to block/limit
# Purpose: Dictionary of nutrients that should be unavailable or limited
# Format: Dict {exchange_id: availability_status}
# Impact: Controls specific nutrient availability beyond standard medium
# Example: {"EX_btn_e": False} to block biotin for auxotrophy testing
# Note: False = blocked (lb=0), True = available, float = specific limit
NUTRIENT_AVAILABILITY = {}

# =============================================================================
# OUTPUT CONFIGURATION SLOTS
# =============================================================================

# SLOT: Figure size for plots (width, height)
# Purpose: Controls the dimensions of generated plots in inches
# Format: Tuple of (width, height) in inches
# Impact: Larger figures provide better detail but use more memory
# Example: (20, 16) for large detailed plots
FIGURE_SIZE = (12, 10)

# SLOT: DPI for saved figures
# Purpose: Controls the resolution of saved figure files
# Format: Integer representing dots per inch
# Impact: Higher DPI produces sharper images but larger file sizes
# Example: 300 for publication quality, 150 for screen display
DPI = 300

# SLOT: Figure format
# Purpose: Format for saving visualizations
# Format: String: "png", "pdf", "svg"
# Impact: File format for output figures
# Example: "png" for raster images
FIGURE_FORMAT = "png"

# =============================================================================
# PRECISION CONFIGURATION
# =============================================================================

# SLOT: Growth rate precision
# Purpose: Number of decimal places for growth rate reporting
# Format: Integer (number of decimal places)
# Impact: Controls decimal precision in output
# Example: 4 for 0.1234, 6 for 0.123456
GROWTH_RATE_PRECISION = 6

# SLOT: Summary precision
# Purpose: Number of decimal places for summary statistics
# Format: Integer (number of decimal places)
# Impact: Controls decimal precision in reports
# Example: 3 for 0.123
SUMMARY_PRECISION = 3

# =============================================================================
# ANALYSIS CONFIGURATION
# =============================================================================

# SLOT: Calculate wildtype baseline
# Purpose: Whether to run wildtype (no knockout) analysis for comparison
# Format: Boolean (True/False)
# Impact: If True, runs analysis both with and without knockouts
# Example: True for gene knockout studies
CALCULATE_WILDT