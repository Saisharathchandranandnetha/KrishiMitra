const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface ChatRequest {
  message?: string;
  language?: string;
  image_base64?: string;
  image_mime_type?: string;
  voice_text?: string;
  voice_language?: string;
  farm_id?: string;
  user_id?: string;
  session_id?: string;
  is_organic?: boolean;
  days_to_harvest?: number;
  latitude?: number;
  longitude?: number;
}

export interface APIResponse<T = any> {
  success: boolean;
  data?: T;
  error?: string;
  trace_id?: string;
}

async function fetchAPI<T>(endpoint: string, options?: RequestInit): Promise<APIResponse<T>> {
  try {
    const res = await fetch(`${API_URL}${endpoint}`, {
      headers: { 'Content-Type': 'application/json' },
      ...options,
    });
    return await res.json();
  } catch (error) {
    return { success: false, error: String(error) };
  }
}

export const api = {
  // Core chat
  chat: (req: ChatRequest) =>
    fetchAPI('/api/chat', { method: 'POST', body: JSON.stringify(req) }),

  // Weather
  getWeather: (lat: number, lon: number, crop?: string) =>
    fetchAPI(`/api/weather?lat=${lat}&lon=${lon}${crop ? `&crop=${crop}` : ''}`),

  // Market
  getMarketPrices: (commodity: string, state?: string) =>
    fetchAPI(`/api/market/${commodity}?state=${state || 'telangana'}`),

  getMSP: (commodity: string) =>
    fetchAPI(`/api/market/msp/${commodity}`),

  getAllMSP: () => fetchAPI('/api/msp'),

  // Audit
  getAuditTrail: (traceId: string) =>
    fetchAPI(`/api/audit/${traceId}`),

  listAuditTrails: (limit = 20) =>
    fetchAPI(`/api/audit?limit=${limit}`),

  getAgentMetrics: () =>
    fetchAPI('/api/metrics/agents'),

  // Farms
  createFarm: (farm: any) =>
    fetchAPI('/api/farms', { method: 'POST', body: JSON.stringify(farm) }),

  listFarms: () => fetchAPI('/api/farms'),

  getFarm: (id: string) => fetchAPI(`/api/farms/${id}`),

  // Diary
  addDiaryEntry: (entry: any) =>
    fetchAPI('/api/diary', { method: 'POST', body: JSON.stringify(entry) }),

  getDiary: (farmId: string) =>
    fetchAPI(`/api/diary/${farmId}`),

  // Notifications
  getNotifications: (userId = 'default') =>
    fetchAPI(`/api/notifications?user_id=${userId}`),

  // Community
  askQuestion: (q: any) =>
    fetchAPI('/api/community/questions', { method: 'POST', body: JSON.stringify(q) }),

  getQuestions: () => fetchAPI('/api/community/questions'),

  // Demo
  getDemoScenarios: () => fetchAPI('/api/demo/scenarios'),

  // Compliance
  getBannedPesticides: () => fetchAPI('/api/compliance/banned-pesticides'),
  getOrganicApproved: () => fetchAPI('/api/compliance/organic-approved'),

  // Schemes
  getAllSchemes: () => fetchAPI('/api/schemes'),

  // Health
  getHealth: () => fetchAPI('/health'),
  getProviderHealth: () => fetchAPI('/health/providers'),
};

// WebSocket connection for streaming
export function createChatWebSocket(
  onMessage: (chunk: any) => void,
  onError?: (error: any) => void,
): WebSocket | null {
  try {
    const wsUrl = API_URL.replace('http', 'ws') + '/ws/chat';
    const ws = new WebSocket(wsUrl);
    ws.onmessage = (event) => {
      try { onMessage(JSON.parse(event.data)); } catch {}
    };
    ws.onerror = (event) => onError?.(event);
    return ws;
  } catch {
    return null;
  }
}

// ===== NEW ENDPOINTS FOR 34 FEATURES =====
export const api2 = {
  // Voice
  tts: (text: string, language: string) => fetchAPI('/api/voice/tts', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text,language})}),
  voiceStats: () => fetchAPI('/api/voice/stats'),
  // Security
  checkInjection: (text: string) => fetchAPI(`/api/security/check-injection?text=${encodeURIComponent(text)}`, {method:'POST'}),
  checkPii: (text: string) => fetchAPI(`/api/security/check-pii?text=${encodeURIComponent(text)}`, {method:'POST'}),
  securityDashboard: () => fetchAPI('/api/security/dashboard'),
  // Eval
  evalScenarios: () => fetchAPI('/api/eval/scenarios'),
  runEval: () => fetchAPI('/api/eval/run', {method:'POST'}),
  // Tools
  cropCalendar: (crop: string) => fetchAPI(`/api/crop-calendar/${crop}`),
  fertilizer: (crop:string,acres=1,soil='medium',stage='vegetative') => fetchAPI(`/api/fertilizer/${crop}?area_acres=${acres}&soil_type=${soil}&stage=${stage}`),
  seeds: (crop: string) => fetchAPI(`/api/seeds/${crop}`),
  yieldPred: (crop:string,acres=1,irr='rainfed') => fetchAPI(`/api/yield-prediction/${crop}?area_acres=${acres}&irrigation=${irr}`),
  compareCrops: (a:string,b:string) => fetchAPI(`/api/compare-crops?crop_a=${a}&crop_b=${b}`),
  irrigation: (crop:string,soil='loamy',m=0.2) => fetchAPI(`/api/irrigation-schedule/${crop}?soil_type=${soil}&soil_moisture=${m}`),
  harvest: (crop:string,date='2025-06-15') => fetchAPI(`/api/harvest-timing/${crop}?sowing_date=${date}`),
  postHarvest: (crop:string) => fetchAPI(`/api/post-harvest/${crop}`),
  // Market
  marketMap: (c:string) => fetchAPI(`/api/market/map/${c}`),
  // Advanced
  comparePlatforms: () => fetchAPI('/api/compare-platforms'),
  adminAnalytics: () => fetchAPI('/api/admin/analytics'),
  successStories: () => fetchAPI('/api/success-stories'),
  proverbs: (lang:string) => fetchAPI(`/api/proverbs/${lang}`),
  safetyCard: (p:string) => fetchAPI(`/api/safety-card/${p}`),
  recommendCrop: (state='telangana',season='kharif') => fetchAPI(`/api/recommend-crop?state=${state}&season=${season}`),
  costDashboard: () => fetchAPI('/api/costs/dashboard'),
  rateLimitStatus: () => fetchAPI('/api/rate-limit/status'),
  consentText: (lang:string) => fetchAPI(`/api/consent/text/${lang}`),
  fallbackChain: () => fetchAPI('/api/providers/fallback-chain'),
  offlineManifest: () => fetchAPI('/api/offline/manifest'),
  schemeAutoFill: (scheme:string,name:string,state:string) => fetchAPI(`/api/schemes/auto-fill?scheme_name=${scheme}&farmer_name=${name}&state=${state}`,{method:'POST'}),
  monsoon: (state='telangana') => fetchAPI(`/api/monsoon?state=${state}`),
  ndvi: () => fetchAPI('/api/satellite/ndvi'),
  peerNetwork: (crop:string) => fetchAPI(`/api/peer-network/${crop}`),
  emergency: (type:string,crop:string) => fetchAPI(`/api/emergency?emergency_type=${type}&crop=${crop}`,{method:'POST'}),
  farmTwin: (id:string) => fetchAPI(`/api/farm-twin/${id}`),
  pnl: (id:string) => fetchAPI(`/api/pnl/${id}`),
  carbonFoot: (id:string,crop:string) => fetchAPI(`/api/carbon-footprint/${id}?crop=${crop}`,{method:'POST'}),
  waterFoot: (id:string,crop:string) => fetchAPI(`/api/water-footprint/${id}?crop=${crop}`,{method:'POST'}),
  loanReady: (id:string) => fetchAPI(`/api/loan-readiness/${id}`,{method:'POST'}),
  exportReady: (crop:string) => fetchAPI(`/api/export-readiness/${crop}`),
  smartNotifs: (id:string) => fetchAPI(`/api/smart-notifications/${id}`),
  platformInfo: () => fetchAPI('/api/platform/info'),
  compareModels: (q:string) => fetchAPI(`/api/compare-models?query=${encodeURIComponent(q)}`,{method:'POST'}),
};
