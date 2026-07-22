'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAppStore } from '@/stores/appStore';
import { t, t as tr } from '@/i18n/translations';

const LANGUAGES = [
  { code: 'en', label: 'English', flag: '🇬🇧' },
  { code: 'hi', label: 'हिंदी', flag: '🇮🇳' },
  { code: 'te', label: 'తెలుగు', flag: '🇮🇳' },
  { code: 'ta', label: 'தமிழ்', flag: '🇮🇳' },
  { code: 'kn', label: 'ಕನ್ನಡ', flag: '🇮🇳' },
];

export default function HomePage() {
  const router = useRouter();
  const { language, setLanguage, theme, toggleTheme } = useAppStore();
  const [mounted, setMounted] = useState(false);
  const [showAllTools, setShowAllTools] = useState(false);

  useEffect(() => { setMounted(true); }, []);

  if (!mounted) return null;

  const farmTools = [
    { href: '/tools/crop-calendar', icon: '📅', name: tr('n_crop_cal',language) },
    { href: '/tools/fertilizer', icon: '🧪', name: tr('n_fert',language) },
    { href: '/schemes', icon: '🏛️', name: tr('n_schemes',language) },
    { href: '/safety-card', icon: '⚠️', name: tr('n_safety',language) },
    { href: '/community', icon: '👥', name: tr('n_community',language) },
  ];

  return (
    <div className="min-h-screen relative overflow-hidden">
      {/* Organic Shapes in Background */}
      <div className="absolute top-0 right-0 w-[800px] h-[800px] bg-marigold-500/10 rounded-full blur-[120px] -translate-y-1/2 translate-x-1/3 pointer-events-none animate-blob"></div>
      <div className="absolute bottom-0 left-0 w-[600px] h-[600px] bg-krishna-500/10 rounded-full blur-[100px] translate-y-1/3 -translate-x-1/4 pointer-events-none animate-blob" style={{animationDelay: '2s'}}></div>

      {/* Header */}
      <header className="fixed top-0 w-full z-50 px-4 py-4 md:px-8">
        <div className="max-w-7xl mx-auto flex items-center justify-between organic-card px-6 py-4 drop-shadow-sm border-none bg-white/60 dark:bg-[#111A13]/80 backdrop-blur-xl">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-2xl bg-krishna-600 flex items-center justify-center text-white text-2xl font-bold shadow-soft cursor-pointer" onClick={() => router.push('/')}>
              🌾
            </div>
            <div>
              <h1 className="text-2xl font-bold font-display tracking-tight text-krishna-900 dark:text-krishna-50">{t('app_name', language)}</h1>
              <p className="text-sm font-medium text-terracotta-600 dark:text-terracotta-400">Your Agricultural Intelligence</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="bg-sand-100 dark:bg-krishna-950 border-2 border-transparent hover:border-krishna-200 dark:hover:border-krishna-800 rounded-xl px-4 py-2 font-medium text-krishna-900 dark:text-sand-50 cursor-pointer focus:outline-none focus:ring-4 focus:ring-krishna-500/20 transition-all font-sans"
            >
              {LANGUAGES.map((l) => (
                <option key={l.code} value={l.code}>{l.flag} {l.label}</option>
              ))}
            </select>
            <button onClick={toggleTheme} className="w-10 h-10 rounded-xl bg-sand-100 dark:bg-krishna-950 flex items-center justify-center hover:bg-sand-200 dark:hover:bg-krishna-900 transition-colors shadow-sm" title="Toggle theme">
              {theme === 'dark' ? '☀️' : '🌙'}
            </button>
          </div>
        </div>
      </header>

      {/* Main Highly-Accessible Hero */}
      <main className="pt-40 pb-24 px-4 relative z-10 flex flex-col items-center justify-center min-h-[85vh]">
        <div className="max-w-3xl w-full mx-auto text-center">
          <h2 className="text-5xl md:text-7xl font-display font-black mb-6 text-krishna-900 dark:text-sand-50 leading-[1.1] animate-slide-up tracking-tight">
            What does your <br/> farm need today?
          </h2>
          
          <p className="text-xl md:text-2xl font-medium text-krishna-800/80 dark:text-sand-200/80 mb-12 animate-slide-up tracking-wide" style={{ animationDelay: '0.1s' }}>
            Speak in your language. Get instant agricultural advice.
          </p>

          {/* Core 3 Actions - Massive Buttons */}
          <div className="flex flex-col gap-6 w-full max-w-2xl mx-auto animate-slide-up" style={{ animationDelay: '0.2s' }}>
            
            {/* Primary Action: Voice Chat */}
            <button 
              onClick={() => router.push('/voice')} 
              className="w-full bg-krishna-600 hover:bg-krishna-500 text-white rounded-[2rem] p-8 shadow-soft flex items-center gap-6 group transition-all duration-300 hover:scale-[1.02] active:scale-[0.98] border-b-8 border-krishna-800"
            >
              <div className="w-20 h-20 rounded-full bg-white/20 flex items-center justify-center text-4xl group-hover:scale-110 transition-transform">
                🎙️
              </div>
              <div className="text-left">
                <div className="text-3xl font-display font-bold mb-1">Talk to KrishiMitra</div>
                <div className="text-lg opacity-90 font-medium">Ask questions in {LANGUAGES.find(l => l.code === language)?.label || 'your language'}</div>
              </div>
            </button>

            {/* Secondary Actions Row */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 w-full">
              
              {/* Diagnose Crop / A-to-Z Assistant */}
              <button 
                onClick={() => router.push('/journey')} 
                className="organic-card p-6 flex items-center gap-5 group hover:border-terracotta-400 border-2 transition-all duration-300 hover:-translate-y-1 text-left"
              >
                <div className="w-16 h-16 rounded-2xl bg-terracotta-100 dark:bg-terracotta-900/40 flex items-center justify-center text-3xl group-hover:scale-110 transition-transform text-terracotta-600">
                  📸
                </div>
                <div>
                  <div className="text-xl font-bold font-display text-krishna-900 dark:text-sand-50 mb-1">A-to-Z Assistant</div>
                  <div className="text-sm font-medium text-krishna-700/70 dark:text-sand-200/70">Track crop & take daily photos</div>
                </div>
              </button>

              {/* Weather & Market */}
              <button 
                onClick={() => router.push('/weather')} 
                className="organic-card p-6 flex items-center gap-5 group hover:border-marigold-400 border-2 transition-all duration-300 hover:-translate-y-1 text-left"
              >
                <div className="w-16 h-16 rounded-2xl bg-marigold-100 dark:bg-marigold-900/40 flex items-center justify-center text-3xl group-hover:scale-110 transition-transform text-marigold-600">
                  🌤️
                </div>
                <div>
                  <div className="text-xl font-bold font-display text-krishna-900 dark:text-sand-50 mb-1">Weather & Market</div>
                  <div className="text-sm font-medium text-krishna-700/70 dark:text-sand-200/70">Mandi prices & forecast</div>
                </div>
              </button>

            </div>
          </div>
        </div>
      </main>

      {/* Expandable Farm Tools Drawer */}
      <section className="px-4 pb-20 relative z-10">
        <div className="max-w-4xl mx-auto">
          <button 
            onClick={() => setShowAllTools(!showAllTools)}
            className="w-full organic-card p-6 flex items-center justify-between hover:bg-sand-100 dark:hover:bg-krishna-900/50 transition-colors border-2 hover:border-krishna-200 dark:hover:border-krishna-700"
          >
            <div className="flex items-center gap-4">
              <span className="text-2xl">🛠️</span>
              <span className="text-xl font-bold font-display text-krishna-900 dark:text-sand-50">Explore All Farm Tools</span>
            </div>
            <span className={`text-2xl transition-transform text-krishna-900 dark:text-sand-50 ${showAllTools ? 'rotate-180' : ''}`}>↓</span>
          </button>

          {showAllTools && (
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mt-4 animate-slide-up">
              {farmTools.map((tool, i) => (
                <button 
                  key={i}
                  onClick={() => router.push(tool.href)}
                  className="organic-card p-5 text-left border-2 hover:border-krishna-400 group"
                >
                  <div className="text-3xl mb-3 group-hover:scale-110 transition-transform origin-left">{tool.icon}</div>
                  <div className="font-bold text-krishna-900 dark:text-sand-50 text-lg">{tool.name || tool.href.split('/').pop()}</div>
                </button>
              ))}
              <button onClick={() => router.push('/dashboard')} className="organic-card p-5 text-left border-2 hover:border-krishna-400 group bg-krishna-50 dark:bg-krishna-900/40">
                <div className="text-3xl mb-3 group-hover:translate-x-1 transition-transform">📋</div>
                <div className="font-bold text-krishna-900 dark:text-sand-50 text-lg">Detailed Dashboard →</div>
              </button>
            </div>
          )}
        </div>
      </section>

    </div>
  );
}
