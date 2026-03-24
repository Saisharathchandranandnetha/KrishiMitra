"""
KrishiMitra Configuration
All environment variables, API keys, model configs, and application settings.
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
from enum import Enum


class Environment(str, Enum):
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    TESTING = "testing"


class LLMProvider(str, Enum):
    NVIDIA_NIM = "nvidia_nim"
    GROQ = "groq"
    GEMINI = "gemini"
    OPENROUTER = "openrouter"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # App
    APP_NAME: str = "KrishiMitra"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: Environment = Environment.DEVELOPMENT
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    CORS_ORIGINS: str = "http://localhost:3000,https://krishimitra.vercel.app"

    # Supabase
    SUPABASE_URL: str = ""
    SUPABASE_ANON_KEY: str = ""
    SUPABASE_SERVICE_KEY: str = ""

    # LLM Providers
    NVIDIA_NIM_API_KEY: str = ""
    NVIDIA_NIM_BASE_URL: str = "https://integrate.api.nvidia.com/v1"
    GROQ_API_KEY: str = ""
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    GEMINI_API_KEY: str = ""
    GEMINI_BASE_URL: str = "https://generativelanguage.googleapis.com/v1beta"
    OPENROUTER_API_KEY: str = ""
    SARVAM_API_KEY: str = ""
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"

    # Model Selection
    PRIMARY_LLM: LLMProvider = LLMProvider.GROQ
    FALLBACK_LLM: LLMProvider = LLMProvider.GEMINI
    EMERGENCY_LLM: LLMProvider = LLMProvider.OPENROUTER
    VISION_LLM: LLMProvider = LLMProvider.NVIDIA_NIM
    VISION_FALLBACK: LLMProvider = LLMProvider.GEMINI

    # Model IDs
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_BACKUP_MODEL: str = "llama-3.1-8b-instant"
    GROQ_FAST_MODEL: str = "llama-3.3-70b-versatile"
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_LITE_MODEL: str = "gemini-2.5-flash-lite"
    GEMINI_EMBEDDING_MODEL: str = "text-embedding-004"
    NVIDIA_VISION_MODEL: str = "microsoft/phi-4-multimodal-instruct"
    NVIDIA_LLM_MODEL: str = "meta/llama-3.3-70b-instruct"
    NVIDIA_EMBEDDING_MODEL: str = "nvidia/nv-embedqa-e5-v5"
    OPENROUTER_MODEL: str = "deepseek/deepseek-chat-v3-0324:free"

    # External APIs
    OPEN_METEO_BASE_URL: str = "https://api.open-meteo.com/v1"
    TOMORROW_IO_BASE_URL: str = "https://api.tomorrow.io/v4"
    TOMORROW_IO_API_KEY: str = ""
    PLANT_ID_API_KEY: str = ""
    AGMARKNET_BASE_URL: str = "https://agmarknet.gov.in"
    SENTINEL_HUB_URL: str = "https://services.sentinel-hub.com"

    # Agent Configuration
    AGENT_TIMEOUT_SECONDS: int = 30
    MAX_RETRIES: int = 3
    CONFIDENCE_THRESHOLD: float = 0.4
    MAX_PARALLEL_AGENTS: int = 4

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 30
    RATE_LIMIT_PER_DAY: int = 500

    # Cache
    CACHE_WEATHER_SECONDS: int = 21600  # 6 hours
    CACHE_MARKET_SECONDS: int = 3600  # 1 hour
    CACHE_SCHEME_SECONDS: int = 86400  # 24 hours

    # Feature Flags
    ENABLE_VOICE_INPUT: bool = True
    ENABLE_IMAGE_ANALYSIS: bool = True
    ENABLE_SATELLITE_NDVI: bool = True
    ENABLE_OFFLINE_MODE: bool = True
    ENABLE_AUDIO_ADVISORY: bool = True
    ENABLE_FARM_DIARY: bool = True
    ENABLE_NOTIFICATIONS: bool = True
    ENABLE_EXPORT_CHECKER: bool = True
    ENABLE_DIGITAL_TWIN: bool = True
    ENABLE_CARBON_FOOTPRINT: bool = True
    ENABLE_COMMUNITY_QA: bool = True
    ENABLE_SUCCESSION_PLANNER: bool = True

    # Market APIs
    DATAGOV_API_KEY: Optional[str] = None
    
    # Caching
    REDIS_URL: str = "redis://localhost:6379/0"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Singleton
settings = Settings()


# Supported Languages
SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "te": "Telugu",
    "ta": "Tamil",
    "kn": "Kannada",
}

# Crop Database Categories
CROP_CATEGORIES = [
    "cereals", "pulses", "oilseeds", "cash_crops",
    "vegetables", "fruits", "spices", "fibers",
]

# Indian States with Agricultural Zones
AGRICULTURAL_ZONES = {
    "telangana": {"zone": "southern_plateau", "rainfall": "medium", "soil": "black_cotton"},
    "andhra_pradesh": {"zone": "southern_coastal", "rainfall": "medium", "soil": "alluvial"},
    "karnataka": {"zone": "southern_plateau", "rainfall": "medium", "soil": "red_laterite"},
    "tamil_nadu": {"zone": "southern_coastal", "rainfall": "low", "soil": "red_sandy"},
    "maharashtra": {"zone": "western_plateau", "rainfall": "medium", "soil": "black_cotton"},
    "madhya_pradesh": {"zone": "central_plateau", "rainfall": "medium", "soil": "black_cotton"},
    "uttar_pradesh": {"zone": "gangetic_plain", "rainfall": "high", "soil": "alluvial"},
    "punjab": {"zone": "northern_plain", "rainfall": "medium", "soil": "alluvial"},
    "rajasthan": {"zone": "western_arid", "rainfall": "low", "soil": "sandy"},
    "gujarat": {"zone": "western_coastal", "rainfall": "low", "soil": "black_cotton"},
    "west_bengal": {"zone": "eastern_plain", "rainfall": "high", "soil": "alluvial"},
    "odisha": {"zone": "eastern_coastal", "rainfall": "high", "soil": "laterite"},
    "bihar": {"zone": "gangetic_plain", "rainfall": "high", "soil": "alluvial"},
    "kerala": {"zone": "southern_coastal", "rainfall": "very_high", "soil": "laterite"},
}

# Banned Pesticides in India (CIB&RC list)
BANNED_PESTICIDES = [
    "endosulfan", "monocrotophos", "methyl_parathion", "phosphamidon",
    "triazophos", "dichlorvos", "phorate", "methomyl", "carbofuran",
    "diazinon", "fenitrothion", "lindane", "captafol", "dalapon",
    "ethyl_mercury_chloride", "maleic_hydrazide", "metoxuron",
    "nitrofen", "paraquat_dimethyl_sulphate", "pentachloro_nitrobenzene",
    "phenyl_mercury_acetate", "sodium_methane_arsonate", "tetradifon",
    "aldicarb", "alachlor", "benomyl", "carbaryl", "diuron",
]

# Organic Certification Rules
ORGANIC_PROHIBITED_INPUTS = [
    "synthetic_fertilizers", "synthetic_pesticides", "gmo_seeds",
    "sewage_sludge", "irradiation", "growth_hormones",
    "synthetic_preservatives", "artificial_colors",
]

# Government Schemes
GOVERNMENT_SCHEMES = {
    "pm_kisan": {
        "name": "PM-KISAN Samman Nidhi",
        "benefit": "INR 6,000/year in 3 installments",
        "eligibility": "All farmer families with cultivable land",
        "exclusions": ["institutional_landholders", "income_tax_payers", "government_employees"],
    },
    "pmfby": {
        "name": "PM Fasal Bima Yojana",
        "benefit": "Crop insurance at subsidized premium",
        "premium": {"kharif": "2%", "rabi": "1.5%", "commercial": "5%"},
        "eligibility": "All farmers growing notified crops",
    },
    "kcc": {
        "name": "Kisan Credit Card",
        "benefit": "Credit up to INR 3 lakh at 4% interest",
        "eligibility": "All farmers, sharecroppers, tenant farmers",
    },
    "soil_health_card": {
        "name": "Soil Health Card Scheme",
        "benefit": "Free soil testing and recommendations",
        "eligibility": "All farmers",
    },
    "pmksy": {
        "name": "PM Krishi Sinchayee Yojana",
        "benefit": "Micro-irrigation subsidy up to 55%",
        "eligibility": "All farmers adopting micro-irrigation",
    },
}

# MSP Rates 2025-26 (INR per quintal)
MSP_RATES = {
    "paddy_common": 2300, "paddy_grade_a": 2320,
    "jowar_hybrid": 3371, "jowar_maldandi": 3421,
    "bajra": 2625, "maize": 2225, "ragi": 4290,
    "arhar_tur": 7550, "moong": 8682, "urad": 7400,
    "groundnut": 6783, "sunflower": 7280, "soybean_yellow": 4892,
    "sesamum": 9267, "nigerseed": 8717,
    "cotton_medium_staple": 7521, "cotton_long_staple": 7921,
    "wheat": 2425, "barley": 1980, "gram": 5650,
    "masur_lentil": 6700, "rapeseed_mustard": 5950,
    "safflower": 5940, "toria": 5950,
    "copra_milling": 11582, "copra_ball": 12100,
    "sugarcane": 340, "jute": 5350,
}
