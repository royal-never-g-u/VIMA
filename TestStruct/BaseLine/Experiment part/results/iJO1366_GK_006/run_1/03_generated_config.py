"""
Gene Deletion Analysis Template Configuration
This file contains all configurable slots for the Gene Deletion analysis template.
Agent system can modify these values to customize the analysis.

This configuration file serves as the central repository for all Gene Deletion template parameters.
Each slot is documented with its purpose, expected values, and impact on the analysis.
"""

# =============================================================================
# CONTEXT / METADATA (inferred from user request)
# =============================================================================
# Inferred context for reproducibility and downstream scripts
USER_ORGANISM = "Escherichia coli K-12 MG1655"
USER_RESEARCH_FOCUS = "gene_essentiality"
USER_PRECISION_LEVEL = "standard"
MODEL_FILE_PATH = "./downloads/iJO1366.mat"  # Local model file provided by user

# =============================================================================
# GENE KNOCKOUT SPECIFICATION
# =============================================================================
# These slots specify which genes to knock out

# SLOT: Genes to knock out
# Purpose: Specifies which gene(s) to knock out in the analysis
# Format: List of gene IDs as strings
# Impact: These specific genes will be knocked out and effects analyzed
# Note: This is the PRIMARY parameter - extract from user's CoreTable
# Example: ["b0025"] for single gene, ["b0048", "b0123"] for multiple genes
GENE_KNOCKOUT_LIST = ["b0431"]

# =============================================================================
# MEDIUM CONFIGURATION
# =============================================================================
# These slots configure the growth medium conditions

# SLOT: Carbon source exchange reaction
# Purpose: Specifies the carbon source for growth medium
# Format: Exchange reaction ID string (e.g., "EX_glc__D_e")
# Impact: Determines primary carbon source for growth
# Standard mappings: glucose="EX_glc__D_e", glycerol="EX_glyc_e", acetate="EX_ac_e"
# Example: "EX_glc__D_e" for glucose minimal medium
CARBON_SOURCE_EXCHANGE = "EX_glc__D_e"

# SLOT: Carbon uptake rate
# Purpose: Maximum uptake rate for carbon source
# Format: Positive number representing mmol/gDW/h
# Impact: Limits carbon availability, affects growth rate
# Range: Typically 5.0 to 20.0 mmol/gDW/h
# Standard: 10.0 mmol/gDW/h for glucose
# Example: 10.0 for standard glucose minimal medium
CARBON_UPTAKE_RATE = 10.0

# SLOT: Oxygen availability
# Purpose: Specifies aerobic or anaerobic conditions
# Format: String: "aerobic" or "anaerobic"
# Impact: Determines oxygen exchange bounds and metabolic pathways
# Example: "aerobic" for aerobic respiration, "anaerobic" for fermentation
OXYGEN_AVAILABILITY = "aerobic"

# SLOT: Oxygen uptake rate
# Purpose: Maximum uptake rate for oxygen (if aerobic)
# Format: Positive number representing mmol/gDW/h (ignored if anaerobic)
# Impact: Limits oxygen availability in aerobic conditions
# Range: Typically 10.0 to 30.0 mmol/gDW/h
# Standard: 20.0 mmol/gDW/h for aerobic conditions
# Example: 20.0 for aerobic, 0.0 for anaerobic (set automatically)
OXYGEN_UPTAKE_RATE = 20.0

# SLOT: Medium type
# Purpose: Specifies the type of growth medium
# Format: String: "minimal", "rich", or "custom"
# Impact: Determines which nutrients are available
# Note: Affects whether alternative carbon sources are blocked
# Example: "minimal" for M9 minimal medium, "rich" for LB medium
MEDIUM_TYPE = "minimal"

# SLOT: Inorganic exchanges to open
# Purpose: List of inorganic exchange reactions to make available
# Format: List of exchange reaction IDs
# Impact: These exchanges set to unlimited uptake (-1000)
# Note: Essential inorganic nutrients for minimal medium
# Example: ["EX_nh4_e", "EX_pi_e", "EX_so4_e"]
INORGANIC_EXCHANGES = [
    "EX_nh4_e", "EX_pi_e", "EX_so4_e", "EX_h2o_e",
    "EX_co2_e", "EX_h_e", "EX_fe2_e", "EX_fe3_e"
]

# SLOT: Block alternative carbon sources
# Purpose: Whether to block other carbon sources for single carbon source condition
# Format: Boolean (True/False)
# Impact: True ensures single carbon source, False allows multiple
# Note: Should be True for minimal medium, False for rich medium
# Example: True for defined single carbon source experiments
BLOCK_ALTERNATIVE_CARBON_SOURCES = True

# =============================================================================
# ESSENTIALITY ANALYSIS
# =============================================================================
# These slots control gene essentiality determination

# SLOT: Essentiality threshold
# Purpose: Growth rate threshold for gene essentiality classification
# Format: Positive number representing h⁻¹
# Impact: Genes causing growth below this are classified as essential
# Range: Typically 0.001 to 0.1 h⁻¹
# Standard: 0.01 h⁻¹ (Baba et al. 2006, Mol Syst Biol)
# Example: 0.01 for strict essentiality definition
ESSENTIALITY_THRESHOLD = 0.01

# SLOT: Calculate wildtype baseline
# Purpose: Whether to calculate WT growth or use provided value
# Format: Boolean (True/False)
# Impact: True calculates WT under specified conditions, False uses BASELINE_GROWTH_RATE
# Note: Should be True for accurate comparison under different conditions
# Example: True for dynamic baseline calculation
CALCULATE_WILDTYPE_BASELINE = True

# SLOT: Baseline growth rate (if not calculated)
