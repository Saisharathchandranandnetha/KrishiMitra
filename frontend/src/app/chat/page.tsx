'use client';

import { useState, useRef, useEffect, useCallback } from 'react';
import { useAppStore, Message } from '@/stores/appStore';
import { api, ChatRequest } from '@/lib/api';
import { t } from '@/i18n/translations';
import { cn, formatCurrency, getConfidenceBadge } from '@/lib/utils';

// Icons as simple components
const SendIcon = () => <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" /></svg>;
const MicIcon = () => <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-14 0m14 0a7 7 0 00-14 0m14 0v1a7 7 0 01-14 0v-1m7 8v4m-4 0h8" /></svg>;
const CameraIcon = () => <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 13a3 3 0 11-6 0 3 3 0 016 0z" /></svg>;
const TraceIcon = () => <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" /></svg>;
const BackIcon = () => <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" /></svg>;
const PlusIcon = () => <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" /></svg>;

export default function ChatPage() {
  const {
    messages, addMessage, updateLastMessage, isLoading, setLoading,
    language, theme, toggleTheme, showTrace, toggleTrace,
    activeTraceId, setActiveTraceId, sessionId, userId, clearMessages,
  } = useAppStore();

  const [input, setInput] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [imageBase64, setImageBase64] = useState<string | null>(null);
  const [traceData, setTraceData] = useState<any>(null);
  const [voiceMode, setVoiceMode] = useState(false);
  const [userLocation, setUserLocation] = useState<{lat: number, lon: number} | null>(null);
  const [locationName, setLocationName] = useState<string>('Auto (GPS)');
  
  // Pre-defined test locations for hackathon demo
  const TEST_LOCATIONS = [
    { name: 'Auto (GPS)', lat: null, lon: null },
    { name: 'Hyderabad, TS (Deccan)', lat: 17.3850, lon: 78.4867 },
    { name: 'Ludhiana, PB (Gangetic)', lat: 30.9010, lon: 75.8573 },
    { name: 'Nashik, MH (Western)', lat: 20.0059, lon: 73.7629 },
    { name: 'Guntur, AP (Coastal)', lat: 16.3067, lon: 80.4365 },
  ];
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => { scrollToBottom(); }, [messages]);

  // Capture user location once smoothly
  useEffect(() => {
    if (locationName === 'Auto (GPS)' && navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (pos) => setUserLocation({ lat: pos.coords.latitude, lon: pos.coords.longitude }),
        (err) => console.log('Geolocation skipped/denied:', err)
      );
    }
  }, [locationName]);

  const handleLocationChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const locName = e.target.value;
    setLocationName(locName);
    const locData = TEST_LOCATIONS.find(l => l.name === locName);
    
    if (locData && locData.lat !== null && locData.lon !== null) {
      setUserLocation({ lat: locData.lat, lon: locData.lon });
    } else if (locName === 'Auto (GPS)' && navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (pos) => setUserLocation({ lat: pos.coords.latitude, lon: pos.coords.longitude }),
        (err) => { console.log('Geolocation skipped/denied:', err); setUserLocation(null); }
      );
    }
  };

  // Voice input using Web Speech API
  const startVoiceInput = useCallback(() => {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      alert('Voice input not supported in this browser. Try Chrome.');
      return;
    }

    const SpeechRecognition = (window as any).webkitSpeechRecognition || (window as any).SpeechRecognition;
    const recognition = new SpeechRecognition();

    const langMap: Record<string, string> = {
      en: 'en-IN', hi: 'hi-IN', te: 'te-IN', ta: 'ta-IN', kn: 'kn-IN',
    };
    recognition.lang = langMap[language] || 'en-IN';
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onstart = () => setIsRecording(true);
    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      setInput(transcript);
      setIsRecording(false);
    };
    recognition.onerror = () => setIsRecording(false);
    recognition.onend = () => setIsRecording(false);

    recognition.start();
  }, [language]);

  // Image upload
  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = () => {
      const result = reader.result as string;
      setImagePreview(result);
      setImageBase64(result.split(',')[1]);
    };
    reader.readAsDataURL(file);
  };

  // Send message
  const sendMessage = async () => {
    const text = input.trim();
    if (!text && !imageBase64) return;

    // Add user message
    const userMsg: Message = {
      id: crypto.randomUUID(),
      role: 'user',
      content: text || 'Analyze this crop image',
      image: imagePreview || undefined,
      language,
      timestamp: new Date(),
    };
    addMessage(userMsg);
    setInput('');
    setImagePreview(null);

    // Add loading assistant message
    const assistantMsg: Message = {
      id: crypto.randomUUID(),
      role: 'assistant',
      content: '',
      timestamp: new Date(),
      isStreaming: true,
    };
    addMessage(assistantMsg);
    setLoading(true);

    try {
      const request: ChatRequest = {
        message: text || undefined,
        language,
        image_base64: imageBase64 || undefined,
        image_mime_type: 'image/jpeg',
        voice_text: isRecording ? text : undefined,
        voice_language: language as any,
        session_id: sessionId,
        user_id: userId,
        latitude: userLocation?.lat,
        longitude: userLocation?.lon,
      };

      const response = await api.chat(request);

      if (response.success && response.data) {
        const advisory = (response.data as any).advisory;
        const traceId = (response.data as any).trace_id;

        // Build formatted content
        let content = advisory.summary || '';
        if (advisory.sections) {
          for (const section of advisory.sections) {
            content += `\n\n**${section.title}**\n${section.content}`;
          }
        }
        content += '\n\n' + (advisory.disclaimer || '');

        updateLastMessage({
          content,
          advisory,
          traceId,
          isStreaming: false,
          cards: buildCards(advisory),
        });

        setActiveTraceId(traceId);

        // AUTO-SPEAK: Read response aloud if voice mode is enabled
        if (voiceMode && advisory.summary) {
          try {
            const ttsRes = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/voice/tts`, {
              method: 'POST', headers: {'Content-Type': 'application/json'},
              body: JSON.stringify({text: advisory.summary.substring(0, 2500), language}),
            });
            const ttsData = await ttsRes.json();
            if (ttsData.data?.audio_base64) {
              const audio = new Audio('data:audio/wav;base64,' + ttsData.data.audio_base64);
              audio.play().catch(() => {
                // Fallback to browser speech synthesis
                const u = new SpeechSynthesisUtterance(advisory.summary);
                const lm: Record<string,string> = {en:'en-IN',hi:'hi-IN',te:'te-IN',ta:'ta-IN',kn:'kn-IN'};
                u.lang = lm[language] || 'en-IN';
                speechSynthesis.speak(u);
              });
            } else {
              // Sarvam failed — use browser TTS
              const u = new SpeechSynthesisUtterance(advisory.summary);
              const lm: Record<string,string> = {en:'en-IN',hi:'hi-IN',te:'te-IN',ta:'ta-IN',kn:'kn-IN'};
              u.lang = lm[language] || 'en-IN';
              speechSynthesis.speak(u);
            }
          } catch(e) {
            // Silent fail — don't break chat
          }
        }

        // Fetch trace data
        if (traceId) {
          const traceResp = await api.getAuditTrail(traceId);
          if (traceResp.success) setTraceData(traceResp.data);
        }
      } else {
        updateLastMessage({
          content: response.error || 'Something went wrong. Please try again.',
          isStreaming: false,
        });
      }
    } catch (error) {
      updateLastMessage({
        content: 'Network error. Please check your connection and try again.',
        isStreaming: false,
      });
    }

    setLoading(false);
    setImageBase64(null);
  };

  const buildCards = (advisory: any): any[] => {
    const cards = [];
    if (advisory.weather_analysis?.current_conditions) {
      cards.push({ type: 'weather', data: advisory.weather_analysis });
    }
    if (advisory.market_analysis?.current_prices?.length) {
      cards.push({ type: 'market', data: advisory.market_analysis });
    }
    if (advisory.scheme_analysis?.matched_schemes?.length) {
      cards.push({ type: 'schemes', data: advisory.scheme_analysis });
    }
    if (advisory.compliance_check) {
      cards.push({ type: 'compliance', data: advisory.compliance_check });
    }
    return cards;
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="h-screen flex flex-col bg-[var(--bg-primary)]">
      {/* Header */}
      <header className="flex items-center justify-between px-4 py-3 border-b border-[var(--border)] glass-card z-10">
        <div className="flex items-center gap-3">
          <a href="/" className="p-2 rounded-lg hover:bg-[var(--bg-secondary)] transition-colors">
            <BackIcon />
          </a>
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center text-white font-bold shadow-md">
            K
          </div>
          <div>
            <h1 className="text-sm font-bold gradient-text">{t('app_name', language)}</h1>
            <div className="flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse-soft" />
              <span className="text-xs text-[var(--text-muted)]">9 agents active</span>
            </div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {/* Live Location Switcher */}
          <select 
            value={locationName} 
            onChange={handleLocationChange}
            className="hidden sm:block text-[10px] bg-[var(--bg-secondary)] border border-[var(--border)] rounded-md px-2 py-1.5 outline-none text-[var(--text-primary)]"
            title="Switch GPS Location to test the Hyper-Local Soil API map"
          >
            {TEST_LOCATIONS.map(loc => (
              <option key={loc.name} value={loc.name}>{loc.name}</option>
            ))}
          </select>

          <button onClick={toggleTrace} className={cn("p-2 rounded-lg transition-colors", showTrace ? "bg-krishna-500/20 text-krishna-500" : "hover:bg-[var(--bg-secondary)]")} title="Toggle decision trail">
            <TraceIcon />
          </button>
          <button onClick={() => clearMessages()} className="p-2 rounded-lg hover:bg-[var(--bg-secondary)] transition-colors" title="New chat">
            <PlusIcon />
          </button>
          <button onClick={toggleTheme} className="p-2 rounded-lg hover:bg-[var(--bg-secondary)] transition-colors">
            {theme === 'dark' ? '☀️' : '🌙'}
          </button>
        </div>
      </header>

      {/* Main content area */}
      <div className="flex-1 flex overflow-hidden">
        {/* Chat panel */}
        <div className={cn("flex-1 flex flex-col", showTrace && "lg:w-3/5")}>
          {/* Messages */}
          <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
            {messages.length === 0 && (
              <div className="flex flex-col items-center justify-center h-full text-center animate-fade-in">
                <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center text-4xl mb-6 shadow-xl">
                  🌾
                </div>
                <h2 className="text-xl font-bold mb-3">{t('welcome', language)}</h2>
                <div className="grid grid-cols-2 gap-3 max-w-md mt-6">
                  {[
                    { text: 'My cotton has white spots', emoji: '🌿' },
                    { text: 'Paddy mandi prices today', emoji: '📊' },
                    { text: 'Which govt schemes am I eligible?', emoji: '🏛️' },
                    { text: 'Should I spray today?', emoji: '🌤️' },
                  ].map((q, i) => (
                    <button key={i} onClick={() => { setInput(q.text); }} className="glass-card p-3 text-left text-sm hover:border-krishna-500 transition-colors group">
                      <span className="text-lg mb-1 block">{q.emoji}</span>
                      <span className="text-[var(--text-secondary)] group-hover:text-[var(--text-primary)]">{q.text}</span>
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((msg) => (
              <div key={msg.id} className={cn("flex animate-slide-up", msg.role === 'user' ? 'justify-end' : 'justify-start')}>
                <div className={cn("max-w-[85%] lg:max-w-[70%] rounded-2xl px-4 py-3", msg.role === 'user'
                  ? 'bg-krishna-600 text-white rounded-br-md'
                  : 'glass-card rounded-bl-md'
                )}>
                  {msg.image && (
                    <img src={msg.image} alt="Uploaded" className="rounded-xl mb-2 max-h-48 object-cover" />
                  )}

                  {msg.isStreaming ? (
                    <div className="typing-indicator py-2">
                      <span /><span /><span />
                    </div>
                  ) : (
                    <div className="text-sm whitespace-pre-wrap leading-relaxed">
                      {msg.content.split('**').map((part, i) =>
                        i % 2 === 1
                          ? <strong key={i} className={msg.role === 'user' ? 'text-white' : 'text-[var(--text-primary)]'}>{part}</strong>
                          : <span key={i}>{part}</span>
                      )}
                    </div>
                  )}

                  {/* Data cards */}
                  {msg.cards && msg.cards.length > 0 && (
                    <div className="mt-3 space-y-2">
                      {msg.cards.map((card: any, i: number) => (
                        <DataCard key={i} card={card} />
                      ))}
                    </div>
                  )}

                  {/* Trace link */}
                  {msg.traceId && (
                    <button onClick={() => { setActiveTraceId(msg.traceId!); if (!showTrace) toggleTrace(); }}
                      className="mt-2 text-xs text-krishna-500 hover:text-krishna-400 flex items-center gap-1">
                      <TraceIcon /> View decision trail
                    </button>
                  )}
                </div>
              </div>
            ))}
            <div ref={messagesEndRef} />
          </div>

          {/* Image preview */}
          {imagePreview && (
            <div className="px-4 py-2 border-t border-[var(--border)]">
              <div className="relative inline-block">
                <img src={imagePreview} alt="Preview" className="h-20 rounded-lg object-cover" />
                <button onClick={() => { setImagePreview(null); setImageBase64(null); }}
                  className="absolute -top-2 -right-2 w-5 h-5 rounded-full bg-red-500 text-white text-xs flex items-center justify-center">
                  ×
                </button>
              </div>
            </div>
          )}

          {/* Input area */}
          <div className="p-4 border-t border-[var(--border)]">
            <div className="flex items-end gap-2 max-w-3xl mx-auto">
              {/* Image upload */}
              <input type="file" ref={fileInputRef} accept="image/*" capture="environment" className="hidden" onChange={handleImageUpload} />
              <button onClick={() => fileInputRef.current?.click()} className="p-2.5 rounded-xl hover:bg-[var(--bg-secondary)] border border-[var(--border)] transition-colors" title="Upload crop photo">
                <CameraIcon />
              </button>

              {/* Voice input */}
              <button onClick={startVoiceInput} className={cn("p-2.5 rounded-xl border transition-all", isRecording
                ? "bg-red-500/20 border-red-500 text-red-500 animate-pulse-soft"
                : "hover:bg-[var(--bg-secondary)] border-[var(--border)]"
              )} title={t('voice_input', language)}>
                <MicIcon />
              </button>

              {/* Text input */}
              <div className="flex-1 relative">
                <textarea
                  ref={inputRef}
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder={t('placeholder', language)}
                  rows={1}
                  className="input-field pr-12 resize-none min-h-[48px] max-h-32"
                  style={{ height: 'auto', overflow: 'hidden' }}
                  onInput={(e) => {
                    const target = e.target as HTMLTextAreaElement;
                    target.style.height = 'auto';
                    target.style.height = Math.min(target.scrollHeight, 128) + 'px';
                  }}
                />
              </div>

              {/* Voice Mode Toggle */}
              <button onClick={() => setVoiceMode(!voiceMode)} title={voiceMode ? 'Voice mode ON — responses will be spoken' : 'Voice mode OFF'}
                className={cn("p-2.5 rounded-xl transition-all", voiceMode
                  ? "bg-green-600 text-white shadow-md shadow-green-500/30"
                  : "bg-[var(--bg-secondary)] text-[var(--text-muted)] hover:text-white"
                )}>
                {voiceMode ? '🔊' : '🔇'}
              </button>

              {/* Send */}
              <button onClick={sendMessage} disabled={isLoading || (!input.trim() && !imageBase64)}
                className={cn("p-2.5 rounded-xl transition-all", (input.trim() || imageBase64) && !isLoading
                  ? "bg-krishna-600 text-white hover:bg-krishna-700 shadow-md hover:shadow-lg"
                  : "bg-[var(--bg-secondary)] text-[var(--text-muted)] cursor-not-allowed"
                )}>
                <SendIcon />
              </button>
            </div>
            <p className="text-[10px] text-[var(--text-muted)] text-center mt-2">
              KrishiMitra may make mistakes. Verify critical advice with local agricultural officers.
            </p>
          </div>
        </div>

        {/* Trace panel (split screen) */}
        {showTrace && (
          <div className="hidden lg:block w-2/5 border-l border-[var(--border)] bg-[var(--bg-secondary)] overflow-y-auto">
            <div className="p-4">
              <h3 className="text-sm font-bold mb-4 flex items-center gap-2">
                <TraceIcon /> Decision Trail
              </h3>
              {traceData ? (
                <TraceTimeline trace={traceData} />
              ) : (
                <p className="text-sm text-[var(--text-muted)]">Send a message to see the AI decision trail here.</p>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// Data Card Component
function DataCard({ card }: { card: any }) {
  if (card.type === 'weather') {
    const w = card.data;
    return (
      <div className="bg-sky-500/10 border border-sky-500/20 rounded-xl p-3 text-xs">
        <div className="font-semibold text-sky-600 dark:text-sky-400 mb-1">🌤️ Weather</div>
        <p>{w.current_conditions?.description} • {w.current_conditions?.temperature}°C</p>
        {w.spray_window?.suitable && <p className="text-green-600 mt-1">✅ Spray window available: {w.spray_window.best_time}</p>}
        {w.frost_risk && <p className="text-red-500 mt-1">⚠️ Frost risk detected!</p>}
        <p className="text-[var(--text-muted)] mt-1">Data: {w.data_freshness}</p>
      </div>
    );
  }

  if (card.type === 'market') {
    const m = card.data;
    return (
      <div className="bg-orange-500/10 border border-orange-500/20 rounded-xl p-3 text-xs">
        <div className="font-semibold text-orange-600 dark:text-orange-400 mb-1">📊 Market - {m.commodity}</div>
        {m.current_prices?.slice(0, 3).map((p: any, i: number) => (
          <div key={i} className="flex justify-between py-0.5">
            <span>{p.mandi_name}</span>
            <span className="font-medium">₹{p.modal_price}/q</span>
          </div>
        ))}
        {m.sell_recommendation && (
          <div className={cn("mt-1 font-semibold", m.sell_recommendation === 'sell_now' ? 'text-green-600' : 'text-yellow-600')}>
            {m.sell_recommendation === 'sell_now' ? '✅ Recommendation: SELL NOW' : '⏳ Recommendation: HOLD'}
          </div>
        )}
      </div>
    );
  }

  if (card.type === 'schemes') {
    const s = card.data;
    return (
      <div className="bg-purple-500/10 border border-purple-500/20 rounded-xl p-3 text-xs">
        <div className="font-semibold text-purple-600 dark:text-purple-400 mb-1">🏛️ Government Schemes</div>
        {s.matched_schemes?.slice(0, 3).map((scheme: any, i: number) => (
          <div key={i} className="py-1 border-b border-purple-500/10 last:border-0">
            <div className="font-medium">{scheme.scheme_name}</div>
            <div className="text-[var(--text-muted)]">{scheme.benefit}</div>
          </div>
        ))}
        {s.total_potential_benefit && (
          <div className="mt-1 font-semibold text-purple-600">Total: {s.total_potential_benefit}</div>
        )}
      </div>
    );
  }

  if (card.type === 'compliance') {
    const c = card.data;
    return (
      <div className={cn("rounded-xl p-3 text-xs border",
        c.status === 'approved' ? 'bg-green-500/10 border-green-500/20' :
        c.status === 'flagged' ? 'bg-yellow-500/10 border-yellow-500/20' :
        'bg-red-500/10 border-red-500/20'
      )}>
        <div className="font-semibold mb-1">
          {c.status === 'approved' ? '✅ Safety Check: Approved' :
           c.status === 'flagged' ? '⚠️ Safety Check: Flagged' :
           '🚫 Safety Check: Blocked'}
        </div>
        {c.violations?.map((v: any, i: number) => (
          <p key={i} className="text-red-600">{v.message}</p>
        ))}
        {c.warnings?.map((w: any, i: number) => (
          <p key={i} className="text-yellow-600">{w.message}</p>
        ))}
      </div>
    );
  }

  return null;
}

// Trace Timeline Component
function TraceTimeline({ trace }: { trace: any }) {
  return (
    <div className="space-y-3">
      <div className="glass-card p-3 text-xs">
        <div className="flex justify-between mb-1">
          <span className="font-semibold">Query</span>
          <span className="text-[var(--text-muted)]">{trace.total_time_ms?.toFixed(0)}ms total</span>
        </div>
        <p className="text-[var(--text-secondary)]">{trace.query}</p>
        <div className="flex gap-3 mt-2">
          <span className="badge-blue badge">{trace.agents_involved} agents</span>
          <span className="badge-green badge">{trace.providers_used?.join(', ')}</span>
          {trace.errors > 0 && <span className="badge-red badge">{trace.errors} errors</span>}
          {trace.fallbacks > 0 && <span className="badge-yellow badge">{trace.fallbacks} fallbacks</span>}
        </div>
      </div>

      {/* Timeline */}
      <div className="relative pl-6">
        <div className="absolute left-2.5 top-0 bottom-0 w-0.5 bg-[var(--border)]" />

        {trace.timeline?.map((step: any, i: number) => (
          <div key={i} className="relative mb-3 animate-slide-in-right" style={{ animationDelay: `${i * 0.1}s` }}>
            <div className={cn("absolute left-[-14px] w-5 h-5 rounded-full border-2 flex items-center justify-center text-[8px] font-bold",
              step.error ? "border-red-500 bg-red-500/20 text-red-500" :
              step.fallback ? "border-yellow-500 bg-yellow-500/20 text-yellow-500" :
              "border-krishna-500 bg-krishna-500/20 text-krishna-500"
            )}>
              {i + 1}
            </div>
            <div className="glass-card p-3 ml-2 text-xs">
              <div className="flex items-center justify-between mb-1">
                <span className="font-semibold capitalize">{step.agent?.replace('_', ' ')}</span>
                <span className="text-[var(--text-muted)]">{step.latency_ms?.toFixed(0)}ms</span>
              </div>
              <p className="text-[var(--text-secondary)] mb-1">{step.output}</p>
              <div className="flex flex-wrap gap-1.5">
                {step.model && <span className="badge badge-blue">{step.model.split('/').pop()}</span>}
                {step.provider && <span className="badge badge-purple">{step.provider}</span>}
                {step.confidence > 0 && <span className={cn("badge", step.confidence > 0.7 ? 'badge-green' : step.confidence > 0.4 ? 'badge-yellow' : 'badge-red')}>
                  {(step.confidence * 100).toFixed(0)}% conf
                </span>}
                {step.fallback && <span className="badge badge-yellow">fallback</span>}
                {step.error && <span className="badge badge-red">error</span>}
              </div>
              {step.guardrails_triggered?.length > 0 && (
                <div className="mt-1 text-yellow-600 text-[10px]">
                  Guardrails triggered: {step.guardrails_triggered.join(', ')}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
