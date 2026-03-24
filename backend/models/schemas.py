"""
KrishiMitra Data Models
Complete Pydantic schemas for all 80 features.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
import uuid


# ============ ENUMS ============

class Language(str, Enum):
    ENGLISH = "en"
    HINDI = "hi"
    TELUGU = "te"
    TAMIL = "ta"
    KANNADA = "kn"


class QueryType(str, Enum):
    CROP_DIAGNOSIS = "crop_diagnosis"
    PEST_IDENTIFICATION = "pest_identification"
    WEATHER_QUERY = "weather_query"
    MARKET_PRICE = "market_price"
    SCHEME_QUERY = "scheme_query"
    FERTILIZER_ADVICE = "fertilizer_advice"
    IRRIGATION_ADVICE = "irrigation_advice"
    SEED_RECOMMENDATION = "seed_recommendation"
    CROP_CALENDAR = "crop_calendar"
    YIELD_PREDICTION = "yield_prediction"
    SELL_TIMING = "sell_timing"
    GENERAL_ADVISORY = "general_advisory"
    SOIL_ANALYSIS = "soil_analysis"
    CROP_COMPARISON = "crop_comparison"
    EMERGENCY = "emergency"
    LOAN_READINESS = "loan_readiness"
    INSURANCE_CLAIM = "insurance_claim"
    EXPORT_CHECK = "export_check"
    ROTATION_PLAN = "rotation_plan"
    FARM_DIARY_ENTRY = "farm_diary_entry"
    CARBON_FOOTPRINT = "carbon_footprint"
    SUCCESSION_PLAN = "succession_plan"


class AgentName(str, Enum):
    INPUT_PROCESSOR = "input_processor"
    ORCHESTRATOR = "orchestrator"
    CROP_DIAGNOSTICIAN = "crop_diagnostician"
    WEATHER_ANALYZER = "weather_analyzer"
    MARKET_INTELLIGENCE = "market_intelligence"
    SCHEME_ADVISOR = "scheme_advisor"
    COMPLIANCE_GUARDIAN = "compliance_guardian"
    ADVISORY_GENERATOR = "advisory_generator"
    AUDIT_LOGGER = "audit_logger"
    LOCATION_INTELLIGENCE = "location_intelligence"
    RESEARCH_AGENT = "research_agent"
    SOIL_ANALYZER = "soil_analyzer"


class ConfidenceLevel(str, Enum):
    HIGH = "high"       # >80%
    MEDIUM = "medium"   # 50-80%
    LOW = "low"         # <50%


class ComplianceStatus(str, Enum):
    APPROVED = "approved"
    FLAGGED = "flagged"
    BLOCKED = "blocked"


class Priority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Season(str, Enum):
    KHARIF = "kharif"
    RABI = "rabi"
    ZAID = "zaid"


# ============ CORE MODELS ============

class Location(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    district: Optional[str] = None
    state: Optional[str] = None
    village: Optional[str] = None


class FarmProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str = ""
    name: str = "My Farm"
    location: Location = Field(default_factory=Location)
    area_hectares: float = 1.0
    soil_type: Optional[str] = None
    irrigation_type: Optional[str] = None  # rainfed, borewell, canal, drip
    current_crops: List[str] = Field(default_factory=list)
    previous_crops: List[str] = Field(default_factory=list)
    organic_certified: bool = False
    budget_per_acre: Optional[float] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class UserProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: Optional[str] = None
    phone: Optional[str] = None
    language: Language = Language.ENGLISH
    state: Optional[str] = None
    district: Optional[str] = None
    farms: List[FarmProfile] = Field(default_factory=list)
    category: Optional[str] = None  # small, marginal, medium, large
    income_bracket: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============ QUERY MODELS ============

class ImageInput(BaseModel):
    base64_data: str
    mime_type: str = "image/jpeg"
    description: Optional[str] = None


class VoiceInput(BaseModel):
    text: str  # Already transcribed
    original_language: Language = Language.ENGLISH
    confidence: float = 1.0


class QueryInput(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    text: Optional[str] = None
    voice: Optional[VoiceInput] = None
    images: List[ImageInput] = Field(default_factory=list)
    language: Language = Language.ENGLISH
    farm_id: Optional[str] = None
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ProcessedQuery(BaseModel):
    id: str
    original_text: str = ""
    normalized_text: str = ""
    detected_language: Language = Language.ENGLISH
    query_type: QueryType = QueryType.GENERAL_ADVISORY
    intent_confidence: float = 0.0
    entities: Dict[str, Any] = Field(default_factory=dict)
    # Extracted entities
    crop_mentioned: Optional[str] = None
    pest_mentioned: Optional[str] = None
    location: Optional[Location] = None
    has_image: bool = False
    image_data: Optional[str] = None
    requires_weather: bool = False
    requires_market: bool = False
    requires_scheme: bool = False
    requires_compliance: bool = False
    farm_profile: Optional[FarmProfile] = None


# ============ AGENT OUTPUT MODELS ============

class CropDiagnosis(BaseModel):
    disease_name: Optional[str] = None
    pest_name: Optional[str] = None
    confidence: float = 0.0
    symptoms_matched: List[str] = Field(default_factory=list)
    severity: str = "unknown"  # mild, moderate, severe
    affected_part: Optional[str] = None  # leaves, stem, root, fruit
    treatments: List[Dict[str, Any]] = Field(default_factory=list)
    organic_treatments: List[Dict[str, Any]] = Field(default_factory=list)
    prevention_measures: List[str] = Field(default_factory=list)
    sources: List[str] = Field(default_factory=list)


class SoilData(BaseModel):
    ph_water: Optional[float] = Field(None, description="Soil pH level (H2O)")
    organic_carbon_g_kg: Optional[float] = Field(None, description="Soil organic carbon in g/kg")
    sand_percent: Optional[float] = None
    silt_percent: Optional[float] = None
    clay_percent: Optional[float] = None
    cation_exchange_capacity: Optional[float] = None

class SoilAnalysis(BaseModel):
    data: Optional[SoilData] = None
    general_recommendation: str = ""
    sources: List[str] = Field(default_factory=list)

class YieldPrediction(BaseModel):
    crop_name: str
    expected_yield_quintals_per_acre: float
    confidence_interval_low: float
    confidence_interval_high: float
    model_version: str
    sources: List[str] = Field(default_factory=list)

class WeatherData(BaseModel):
    location: Location = Field(default_factory=Location)
    forecast_date: str = ""
    temperature_max: Optional[float] = None
    temperature_min: Optional[float] = None
    humidity: Optional[float] = None
    rainfall_mm: Optional[float] = None
    wind_speed_kmh: Optional[float] = None
    soil_moisture: Optional[float] = None
    evapotranspiration: Optional[float] = None
    uv_index: Optional[float] = None


class WeatherAnalysis(BaseModel):
    current_conditions: Dict[str, Any] = Field(default_factory=dict)
    forecast_7day: List[WeatherData] = Field(default_factory=list)
    spray_window: Optional[Dict[str, Any]] = None
    frost_risk: bool = False
    heat_wave_risk: bool = False
    drought_risk: bool = False
    monsoon_status: Optional[str] = None
    agricultural_advisory: str = ""
    data_freshness: str = "live"  # live, cached, stale
    data_timestamp: Optional[datetime] = None
    sources: List[str] = Field(default_factory=list)


class MandiPrice(BaseModel):
    mandi_name: str
    district: str
    state: str
    commodity: str
    variety: Optional[str] = None
    min_price: float = 0
    max_price: float = 0
    modal_price: float = 0
    date: str = ""
    distance_km: Optional[float] = None
    transport_cost: Optional[float] = None
    net_profit_per_quintal: Optional[float] = None


class MarketAnalysis(BaseModel):
    commodity: str = ""
    current_prices: List[MandiPrice] = Field(default_factory=list)
    msp_rate: Optional[float] = None
    price_trend_7d: Optional[str] = None  # rising, falling, stable
    price_trend_30d: Optional[str] = None
    sell_recommendation: Optional[str] = None  # sell_now, hold, wait
    sell_reasoning: str = ""
    best_mandi: Optional[MandiPrice] = None
    profitability: Optional[Dict[str, Any]] = None
    sources: List[str] = Field(default_factory=list)


class SchemeMatch(BaseModel):
    scheme_id: str
    scheme_name: str
    benefit: str
    eligibility_status: str = "likely_eligible"  # eligible, likely_eligible, check_required, not_eligible
    eligibility_reasoning: str = ""
    application_steps: List[str] = Field(default_factory=list)
    required_documents: List[str] = Field(default_factory=list)
    deadline: Optional[str] = None
    portal_url: Optional[str] = None


class SchemeAnalysis(BaseModel):
    matched_schemes: List[SchemeMatch] = Field(default_factory=list)
    total_potential_benefit: str = ""
    priority_scheme: Optional[SchemeMatch] = None
    sources: List[str] = Field(default_factory=list)


class ComplianceCheck(BaseModel):
    status: ComplianceStatus = ComplianceStatus.APPROVED
    checks_performed: List[Dict[str, Any]] = Field(default_factory=list)
    violations: List[Dict[str, Any]] = Field(default_factory=list)
    warnings: List[Dict[str, Any]] = Field(default_factory=list)
    alternatives_suggested: List[Dict[str, Any]] = Field(default_factory=list)
    organic_compliant: bool = True
    mrl_compliant: bool = True
    environmental_safe: bool = True
    phi_respected: bool = True


# ============ FEATURE-SPECIFIC MODELS ============

# Feature 10: Crop Calendar
class CropCalendarEntry(BaseModel):
    week: int
    activity: str
    details: str
    inputs_needed: List[str] = Field(default_factory=list)
    estimated_cost: Optional[float] = None


class CropCalendar(BaseModel):
    crop: str
    season: Season
    start_date: str
    end_date: str
    total_duration_days: int = 0
    activities: List[CropCalendarEntry] = Field(default_factory=list)


# Feature 12: Fertilizer Calculator
class FertilizerRecommendation(BaseModel):
    crop: str
    growth_stage: str
    nitrogen_kg_per_acre: float = 0
    phosphorus_kg_per_acre: float = 0
    potassium_kg_per_acre: float = 0
    organic_alternatives: List[str] = Field(default_factory=list)
    application_method: str = ""
    timing: str = ""
    estimated_cost: float = 0


# Feature 25: Crop Profitability
class CropProfitability(BaseModel):
    crop: str
    area_acres: float = 1.0
    input_costs: Dict[str, float] = Field(default_factory=dict)
    total_input_cost: float = 0
    expected_yield_quintals: float = 0
    expected_price_per_quintal: float = 0
    expected_revenue: float = 0
    expected_profit: float = 0
    break_even_yield: float = 0
    roi_percentage: float = 0


# Feature 57: Farm Diary
class FarmDiaryEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    farm_id: str
    date: str
    activity_type: str  # planting, spraying, fertilizing, irrigating, harvesting, observation
    description: str
    inputs_used: List[Dict[str, Any]] = Field(default_factory=list)
    cost: Optional[float] = None
    weather_conditions: Optional[str] = None
    photos: List[str] = Field(default_factory=list)
    ai_notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Feature 65: Digital Farm Twin
class FarmTwinState(BaseModel):
    farm_id: str
    date: str
    crop_growth_stage: str = ""
    soil_moisture_level: float = 0
    nutrient_levels: Dict[str, float] = Field(default_factory=dict)
    pest_risk_score: float = 0
    disease_risk_score: float = 0
    predicted_yield: float = 0
    weather_impact_score: float = 0
    overall_health_score: float = 0  # 0-100
    recommendations: List[str] = Field(default_factory=list)


# Feature 66: Loan Readiness
class LoanReadinessReport(BaseModel):
    farmer_name: str = ""
    farm_details: Dict[str, Any] = Field(default_factory=dict)
    crop_plan: List[Dict[str, Any]] = Field(default_factory=list)
    projected_revenue: float = 0
    projected_expenses: float = 0
    projected_profit: float = 0
    repayment_capacity: float = 0
    credit_score_estimate: str = ""  # good, moderate, needs_improvement
    recommended_loan_amount: float = 0
    recommended_scheme: str = ""
    generated_at: datetime = Field(default_factory=datetime.utcnow)


# Feature 72: Insurance Claim
class InsuranceClaimDraft(BaseModel):
    farmer_name: str = ""
    policy_number: Optional[str] = None
    crop: str = ""
    area_affected_hectares: float = 0
    cause_of_loss: str = ""
    date_of_loss: str = ""
    estimated_damage_percentage: float = 0
    estimated_financial_loss: float = 0
    weather_proof: Dict[str, Any] = Field(default_factory=dict)
    photos_attached: int = 0
    supporting_evidence: List[str] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=datetime.utcnow)


# Feature 74: Seasonal P&L
class SeasonalPnL(BaseModel):
    farm_id: str
    season: str
    crop: str
    period: str  # e.g., "Kharif 2025"
    revenue: Dict[str, float] = Field(default_factory=dict)
    total_revenue: float = 0
    expenses: Dict[str, float] = Field(default_factory=dict)
    total_expenses: float = 0
    net_profit: float = 0
    profit_per_acre: float = 0
    comparison_with_previous: Optional[Dict[str, Any]] = None


# Feature 75: Smart Notifications
class Notification(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    type: str  # weather_alert, price_alert, pest_alert, scheme_deadline, spray_window
    priority: Priority = Priority.MEDIUM
    title: str
    message: str
    action_url: Optional[str] = None
    read: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Feature 56: Carbon Footprint
class CarbonFootprint(BaseModel):
    farm_id: str
    period: str
    total_emissions_kg_co2: float = 0
    breakdown: Dict[str, float] = Field(default_factory=dict)
    comparison_with_average: Optional[str] = None
    reduction_suggestions: List[str] = Field(default_factory=list)
    carbon_credit_potential: Optional[float] = None


# Feature 76: Export Readiness
class ExportReadiness(BaseModel):
    crop: str
    target_country: str = ""
    phytosanitary_compliant: bool = False
    mrl_compliant: bool = False
    packaging_requirements: List[str] = Field(default_factory=list)
    certifications_needed: List[str] = Field(default_factory=list)
    readiness_score: float = 0  # 0-100
    gaps: List[str] = Field(default_factory=list)
    estimated_export_price: Optional[float] = None


# Feature 60: Crop Comparison
class CropComparison(BaseModel):
    crop_a: str
    crop_b: str
    comparison: Dict[str, Dict[str, Any]] = Field(default_factory=dict)
    # Keys: water_requirement, input_cost, expected_yield, market_price, risk_level, profit_potential
    recommendation: str = ""
    reasoning: str = ""


# Feature 54: Rotation Plan
class RotationPlan(BaseModel):
    farm_id: str
    seasons: List[Dict[str, Any]] = Field(default_factory=list)
    # Each: {season, crop, reasoning, expected_yield, soil_benefit}
    soil_health_impact: str = ""
    three_year_profit_projection: float = 0


# Feature 80: Succession Plan
class SuccessionPlan(BaseModel):
    farm_id: str
    current_situation: Dict[str, Any] = Field(default_factory=dict)
    five_year_plan: List[Dict[str, Any]] = Field(default_factory=list)
    skill_development_needed: List[str] = Field(default_factory=list)
    diversification_suggestions: List[str] = Field(default_factory=list)
    financial_milestones: List[Dict[str, Any]] = Field(default_factory=list)


# ============ ADVISORY OUTPUT ============

class AdvisorySection(BaseModel):
    title: str
    content: str
    confidence: ConfidenceLevel = ConfidenceLevel.HIGH
    sources: List[str] = Field(default_factory=list)
    data: Optional[Dict[str, Any]] = None


class Advisory(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    query_id: str
    language: Language = Language.ENGLISH
    summary: str = ""
    sections: List[AdvisorySection] = Field(default_factory=list)
    crop_diagnosis: Optional[CropDiagnosis] = None
    weather_analysis: Optional[WeatherAnalysis] = None
    market_analysis: Optional[MarketAnalysis] = None
    scheme_analysis: Optional[SchemeAnalysis] = None
    compliance_check: Optional[ComplianceCheck] = None
    fertilizer_recommendation: Optional[FertilizerRecommendation] = None
    crop_calendar: Optional[CropCalendar] = None
    crop_profitability: Optional[CropProfitability] = None
    crop_comparison: Optional[CropComparison] = None
    loan_readiness: Optional[LoanReadinessReport] = None
    insurance_claim: Optional[InsuranceClaimDraft] = None
    rotation_plan: Optional[RotationPlan] = None
    carbon_footprint: Optional[CarbonFootprint] = None
    export_readiness: Optional[ExportReadiness] = None
    succession_plan: Optional[SuccessionPlan] = None
    farm_twin: Optional[FarmTwinState] = None
    notifications: List[Notification] = Field(default_factory=list)
    audio_url: Optional[str] = None
    overall_confidence: ConfidenceLevel = ConfidenceLevel.HIGH
    disclaimer: str = "This advisory is AI-generated. Always consult local agricultural officers for critical decisions."
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    generation_time_ms: float = 0
    agents_used: List[str] = Field(default_factory=list)
    trace_id: str = Field(default_factory=lambda: str(uuid.uuid4()))


# ============ AUDIT TRAIL ============

class AgentDecision(BaseModel):
    agent_name: AgentName
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    input_summary: str = ""
    output_summary: str = ""
    model_used: str = ""
    provider_used: str = ""
    confidence: float = 0.0
    tokens_used: int = 0
    latency_ms: float = 0
    tool_calls: List[Dict[str, Any]] = Field(default_factory=list)
    guardrails_checked: List[str] = Field(default_factory=list)
    guardrails_triggered: List[str] = Field(default_factory=list)
    error: Optional[str] = None
    fallback_used: bool = False
    fallback_reason: Optional[str] = None


class AuditTrail(BaseModel):
    trace_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    query_id: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    query_summary: str = ""
    decisions: List[AgentDecision] = Field(default_factory=list)
    total_latency_ms: float = 0
    total_tokens_used: int = 0
    providers_used: List[str] = Field(default_factory=list)
    errors_encountered: int = 0
    fallbacks_used: int = 0
    compliance_status: ComplianceStatus = ComplianceStatus.APPROVED
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None


# ============ API RESPONSE MODELS ============

class APIResponse(BaseModel):
    success: bool = True
    data: Optional[Any] = None
    error: Optional[str] = None
    trace_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class StreamChunk(BaseModel):
    type: str  # "text", "agent_start", "agent_end", "card", "audio", "done", "error"
    agent: Optional[str] = None
    content: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# ============ COMMUNITY Q&A (Feature 73) ============

class CommunityQuestion(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    question: str
    crop: Optional[str] = None
    district: Optional[str] = None
    ai_answer: Optional[str] = None
    expert_answer: Optional[str] = None
    upvotes: int = 0
    status: str = "open"  # open, ai_answered, expert_answered, closed
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============ WATER FOOTPRINT (Feature 71) ============

class WaterFootprint(BaseModel):
    farm_id: str
    crop: str
    season: str
    total_water_liters: float = 0
    irrigation_water: float = 0
    rainfall_water: float = 0
    water_per_kg_produce: float = 0
    district_average: Optional[float] = None
    efficiency_score: float = 0  # 0-100
    saving_suggestions: List[str] = Field(default_factory=list)


# ============ POST HARVEST (Feature 68) ============

class PostHarvestAdvice(BaseModel):
    crop: str
    storage_type: str = ""
    optimal_temperature: Optional[str] = None
    optimal_humidity: Optional[str] = None
    max_storage_days: int = 0
    spoilage_risk_factors: List[str] = Field(default_factory=list)
    nearest_cold_storage: Optional[Dict[str, Any]] = None
    preservation_tips: List[str] = Field(default_factory=list)


# ============ HARVEST TIMING (Feature 67) ============

class HarvestTiming(BaseModel):
    crop: str
    optimal_harvest_date: str = ""
    current_growth_stage: str = ""
    days_to_maturity: int = 0
    weather_window: str = ""
    market_timing_advice: str = ""
    combined_recommendation: str = ""
    confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM
