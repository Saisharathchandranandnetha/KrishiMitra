'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAppStore } from '@/stores/appStore';
import { t, t as tr } from '@/i18n/translations';

const FEATURE_KEYS = [
  { icon: '🌾', key: 'diagnosis', color: 'from-green-500 to-emerald-600' },
  { icon: '🌤️', key: 'weather', color: 'from-blue-500 to-cyan-600' },
  { icon: '📊', key: 'market', color: 'from-orange-500 to-amber-600' },
  { icon: '🏛️', key: 'schemes', color: 'from-purple-500 to-violet-600' },
  { icon: '🎙️', key: 'voice', color: 'from-teal-500 to-cyan-600' },
  { icon: '🛡️', key: 'safety', color: 'from-red-500 to-rose-600' },
  { icon: '🔒', key: 'security', color: 'from-yellow-500 to-orange-600' },
  { icon: '📋', key: 'audit', color: 'from-indigo-500 to-blue-600' },
];

const LANGUAGES = [
  { code: 'en', label: 'English', flag: '🇬🇧' },
  { code: 'hi', label: 'हिंदी', flag: '🇮🇳' },
  { code: 'te', label: 'తెలుగు', flag: '🇮🇳' },
  { code: 'ta', label: 'தமிழ்', flag: '🇮🇳' },
  { code: 'kn', label: 'ಕನ್ನಡ', flag: '🇮🇳' },
];

const STATS = [
  { value: '86', label: 'API Endpoints' },
  { value: '9', label: 'AI Agents' },
  { value: '5', label: 'Languages' },
  { value: '5', label: 'LLM Providers' },
];

export default function HomePage() {
  const router = useRouter();
  const { language, setLanguage, theme, toggleTheme } = useAppStore();
  const [mounted, setMounted] = useState(false);

  useEffect(() => { setMounted(true); }, []);

  if (!mounted) return null;

  return (
    <div className="min-h-screen bg-[var(--bg-primary)]">
      {/* Header */}
      <header className="fixed top-0 w-full z-50 glass-card border-b border-[var(--border)] px-4 py-3">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center text-white text-xl font-bold shadow-lg">
              K
            </div>
            <div>
              <h1 className="text-lg font-bold gradient-text">{t('app_name', language)}</h1>
              <p className="text-xs text-[var(--text-muted)]">{t('tagline', language)}</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="bg-[var(--bg-secondary)] border border-[var(--border)] rounded-lg px-3 py-1.5 text-sm text-[var(--text-primary)] focus:outline-none focus:ring-2 focus:ring-krishna-500/30"
            >
              {LANGUAGES.map((l) => (
                <option key={l.code} value={l.code}>{l.flag} {l.label}</option>
              ))}
            </select>
            <button onClick={toggleTheme} className="p-2 rounded-lg hover:bg-[var(--bg-secondary)] transition-colors" title="Toggle theme">
              {theme === 'dark' ? '☀️' : '🌙'}
            </button>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="pt-28 pb-16 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-krishna-500/10 border border-krishna-500/20 text-krishna-600 dark:text-krishna-400 text-sm font-medium mb-6 animate-fade-in">
            <span className="w-2 h-2 rounded-full bg-krishna-500 animate-pulse-soft" />
            ET GenAI Hackathon 2026 — Problem Statement 5
          </div>

          <h2 className="text-4xl md:text-6xl font-bold mb-6 animate-slide-up">
            {t('hero_title_1', language)}{' '}
            <span className="gradient-text">{	('hero_title_2', language)}</span>
          </h2>

          <p className="text-lg md:text-xl text-[var(--text-secondary)] max-w-2xl mx-auto mb-10 animate-slide-up" style={{ animationDelay: '0.1s' }}>
            {t('hero_desc', language)}
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center animate-slide-up" style={{ animationDelay: '0.2s' }}>
            <button onClick={() => router.push('/chat')} className="btn-primary text-lg px-8 py-3.5 rounded-2xl shadow-lg hover:shadow-xl hover:shadow-krishna-500/20 transition-all">
              {t('cta_chat', language)}
            </button>
            <button onClick={() => router.push('/dashboard')} className="btn-secondary text-lg px-8 py-3.5 rounded-2xl">
              {t('cta_dashboard', language)}
            </button>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-4 gap-4 mt-14 max-w-lg mx-auto animate-slide-up" style={{ animationDelay: '0.3s' }}>
            {STATS.map((stat, i) => (
              <div key={i} className="text-center">
                <div className="text-2xl md:text-3xl font-bold gradient-text">{stat.value}</div>
                <div className="text-xs text-[var(--text-muted)] mt-1">{stat.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="py-16 px-4 bg-[var(--bg-secondary)]">
        <div className="max-w-6xl mx-auto">
          <h3 className="text-2xl font-bold text-center mb-12">
            {t('section_features', language)} <span className="gradient-text">{t('section_features_2', language)}</span>
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {FEATURE_KEYS.map((f, i) => (
              <div key={i} className="glass-card p-6 card-hover animate-slide-up" style={{ animationDelay: `${0.1 * i}s` }}>
                <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${f.color} flex items-center justify-center text-2xl mb-4 shadow-lg`}>
                  {f.icon}
                </div>
                <h4 className="text-lg font-semibold mb-2">{t(`feat_${f.key}`, language)}</h4>
                <p className="text-sm text-[var(--text-secondary)]">{t(`feat_${f.key}_d`, language)}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* All Features Navigation */}
      <section className="py-16 px-4">
        <div className="max-w-6xl mx-auto">
          <h3 className="text-2xl font-bold text-center mb-4">{t('section_explore', language)} <span className="gradient-text">{t('section_explore_2', language)}</span></h3>
          <p className="text-[var(--text-secondary)] text-center mb-10">{t('section_explore_desc', language)}</p>
          
          {[
            { title: '🤖 ' + t('nav_ai', language), items: [
              { href: '/chat', icon: '💬', name: tr('n_chat',language), desc: tr('n_chat_d',language) },
              { href: '/voice', icon: '🎙️', name: tr('n_voice',language), desc: tr('n_voice_d',language) },
              { href: '/whatsapp', icon: '📱', name: tr('n_whatsapp',language), desc: tr('n_whatsapp_d',language) },
              { href: '/trace', icon: '🔍', name: tr('n_trace',language), desc: tr('n_trace_d',language) },
            ]},
            { title: '🌾 ' + t('nav_tools', language), items: [
              { href: '/tools/crop-calendar', icon: '📅', name: tr('n_crop_cal',language), desc: tr('n_crop_cal_d',language) },
              { href: '/tools/fertilizer', icon: '🧪', name: tr('n_fert',language), desc: tr('n_fert_d',language) },
              { href: '/tools/seeds', icon: '🌱', name: tr('n_seeds',language), desc: tr('n_seeds_d',language) },
              { href: '/tools/irrigation', icon: '💧', name: tr('n_irrig',language), desc: tr('n_irrig_d',language) },
              { href: '/tools/yield', icon: '📈', name: tr('n_yield',language), desc: tr('n_yield_d',language) },
              { href: '/tools/compare', icon: '⚖️', name: tr('n_compare_crop',language), desc: tr('n_compare_crop_d',language) },
              { href: '/recommend', icon: '🌿', name: tr('n_recommend',language), desc: tr('n_recommend_d',language) },
              { href: '/tools/harvest', icon: '🌾', name: tr('n_harvest',language), desc: tr('n_harvest_d',language) },
              { href: '/tools/post-harvest', icon: '📦', name: tr('n_post',language), desc: tr('n_post_d',language) },
            ]},
            { title: '📊 ' + t('nav_intel', language), items: [
              { href: '/weather', icon: '🌤️', name: tr('n_weather',language), desc: tr('n_weather_d',language) },
              { href: '/market', icon: '📊', name: tr('n_market',language), desc: tr('n_market_d',language) },
              { href: '/tools/msp', icon: '💰', name: tr('n_msp',language), desc: tr('n_msp_d',language) },
              { href: '/schemes', icon: '🏛️', name: tr('n_schemes',language), desc: tr('n_schemes_d',language) },
              { href: '/proverbs', icon: '🌤️', name: tr('n_proverbs',language), desc: tr('n_proverbs_d',language) },
            ]},
            { title: '🏠 ' + t('nav_farm', language), items: [
              { href: '/farm', icon: '🏡', name: tr('n_farm',language), desc: tr('n_farm_d',language) },
              { href: '/safety-card', icon: '⚠️', name: tr('n_safety',language), desc: tr('n_safety_d',language) },
              { href: '/emergency', icon: '🆘', name: tr('n_emergency',language), desc: tr('n_emergency_d',language) },
              { href: '/community', icon: '👥', name: tr('n_community',language), desc: tr('n_community_d',language) },
              { href: '/notifications', icon: '🔔', name: tr('n_alerts',language), desc: tr('n_alerts_d',language) },
              { href: '/success-stories', icon: '⭐', name: tr('n_stories',language), desc: tr('n_stories_d',language) },
            ]},
            { title: '🛡️ ' + t('nav_sec', language), items: [
              { href: '/security', icon: '🛡️', name: tr('n_security',language), desc: tr('n_security_d',language) },
              { href: '/eval', icon: '🧪', name: tr('n_eval',language), desc: tr('n_eval_d',language) },
              { href: '/consent', icon: '🔒', name: tr('n_consent',language), desc: tr('n_consent_d',language) },
            ]},
            { title: '⚙️ ' + t('nav_admin', language), items: [
              { href: '/admin', icon: '📊', name: tr('n_admin_page',language), desc: tr('n_admin_page_d',language) },
              { href: '/costs', icon: '💰', name: tr('n_costs',language), desc: tr('n_costs_d',language) },
              { href: '/fallback', icon: '🔄', name: tr('n_fallback',language), desc: tr('n_fallback_d',language) },
              { href: '/compare-platforms', icon: '⚔️', name: tr('n_vs',language), desc: tr('n_vs_d',language) },
              { href: '/dashboard', icon: '📋', name: tr('n_dashboard',language), desc: tr('n_dashboard_d',language) },
              { href: '/settings', icon: '⚙️', name: tr('n_settings_page',language), desc: tr('n_settings_page_d',language) },
            ]},
          ].map((section, si) => (
            <div key={si} className="mb-8">
              <h4 className="text-sm font-bold text-[var(--text-muted)] uppercase tracking-wider mb-3">{section.title}</h4>
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
                {section.items.map((item, i) => (
                  <button key={i} onClick={() => router.push(item.href)} className="glass-card p-4 text-left card-hover group">
                    <div className="text-2xl mb-2">{item.icon}</div>
                    <div className="text-sm font-semibold text-[var(--text-primary)] group-hover:text-krishna-400 transition-colors">{item.name}</div>
                    <div className="text-xs text-[var(--text-muted)]">{item.desc}</div>
                  </button>
                ))}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Architecture Section */}
      <section className="py-16 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <h3 className="text-2xl font-bold mb-4">{t('section_arch', language)} <span className="gradient-text">{t('section_arch_2', language)}</span></h3>
          <p className="text-[var(--text-secondary)] mb-10">{t('section_arch_desc', language)}</p>

          <div className="grid grid-cols-3 md:grid-cols-5 gap-3">
            {['Input Processor', 'Orchestrator', 'Crop Diagnostician', 'Weather Analyzer', 'Market Intelligence', 'Scheme Advisor', 'Compliance Guardian', 'Advisory Generator', 'Audit Logger'].map((agent, i) => (
              <div key={i} className="glass-card p-3 text-center">
                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-krishna-500 to-emerald-600 mx-auto mb-2 flex items-center justify-center text-white text-xs font-bold">
                  {i + 1}
                </div>
                <p className="text-xs font-medium text-[var(--text-secondary)]">{agent}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-16 px-4 bg-gradient-to-r from-krishna-600 to-emerald-600 text-white">
        <div className="max-w-3xl mx-auto text-center">
          <h3 className="text-3xl font-bold mb-4">{t('cta_bottom_title', language)}</h3>
          <p className="text-lg opacity-90 mb-8">{t('cta_bottom_desc', language)}</p>
          <button onClick={() => router.push('/chat')} className="bg-white text-krishna-700 font-bold px-10 py-4 rounded-2xl text-lg hover:bg-krishna-50 transition-all shadow-xl hover:shadow-2xl active:scale-[0.98]">
            {t('cta_bottom_btn', language)}
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-4 border-t border-[var(--border)]">
        <div className="max-w-6xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
          <p className="text-sm text-[var(--text-muted)]">KrishiMitra — ET GenAI Hackathon 2026 | Problem Statement 5</p>
          <div className="flex items-center gap-4 text-sm text-[var(--text-muted)]">
            <span>NVIDIA NIM</span>
            <span>•</span>
            <span>Groq</span>
            <span>•</span>
            <span>Gemini</span>
            <span>•</span>
            <span>OpenRouter</span>
            <span>•</span>
            <span>Sarvam AI</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
