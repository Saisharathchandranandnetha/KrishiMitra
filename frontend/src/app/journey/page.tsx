'use client';

import { useState, useRef } from 'react';
import { useRouter } from 'next/navigation';

export default function JourneyPage() {
  const router = useRouter();
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [insight, setInsight] = useState<string | null>(null);

  const handlePhotoUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setAnalyzing(true);
      // Simulate fast execution of backend diagnosis
      setTimeout(() => {
        setAnalyzing(false);
        setInsight("Your Cotton looks perfectly healthy! Keep soil moisture up; light rain expected tomorrow.");
      }, 1500);
    }
  };

  return (
    <div className="min-h-screen relative overflow-hidden font-sans">
      {/* Organic Shapes */}
      <div className="absolute top-0 right-0 w-[600px] h-[600px] bg-krishna-500/10 rounded-full blur-[100px] -translate-y-1/2 translate-x-1/2 pointer-events-none"></div>
      
      {/* Navigation */}
      <nav className="relative z-10 px-4 py-4 md:px-8 max-w-4xl mx-auto flex items-center justify-between">
        <button 
          onClick={() => router.push('/')}
          className="w-12 h-12 rounded-2xl organic-card flex items-center justify-center hover:bg-sand-100 transition-colors shadow-sm"
        >
          <span className="text-xl">←</span>
        </button>
        <div className="font-display font-bold text-xl text-krishna-900 dark:text-sand-50">My Crop Assistant</div>
        <div className="w-12"></div> {/* Spacer */}
      </nav>

      <main className="relative z-10 px-4 pb-20 max-w-2xl mx-auto mt-4">
        
        {/* Crop Status Banner */}
        <section className="animate-slide-up">
          <div className="flex items-end justify-between mb-2">
            <div>
              <h1 className="text-4xl font-display font-black text-krishna-900 dark:text-sand-50 tracking-tight">Day 45</h1>
              <p className="text-lg font-medium text-terracotta-600 dark:text-terracotta-400">Cotton — Warangal Field</p>
            </div>
            <div className="bg-krishna-100 dark:bg-krishna-900/40 text-krishna-800 dark:text-krishna-300 px-4 py-1.5 rounded-full text-sm font-bold tracking-wide">
              Vegetative Stage
            </div>
          </div>
          <div className="w-full h-3 bg-sand-200 dark:bg-krishna-900 rounded-full mt-4 overflow-hidden">
            <div className="h-full bg-krishna-500 rounded-full w-[35%]"></div>
          </div>
          <div className="flex justify-between text-xs font-semibold text-krishna-700/60 dark:text-sand-200/50 mt-2 uppercase tracking-wider">
            <span>Planted</span>
            <span>Harvest (est. 130 Days)</span>
          </div>
        </section>

        {/* Daily Fast Check-in */}
        <section className="mt-10 animate-slide-up" style={{animationDelay: '0.1s'}}>
          <h2 className="text-2xl font-display font-bold text-krishna-900 dark:text-sand-50 mb-4">Today's Check-in</h2>
          
          <input 
            type="file" 
            accept="image/*" 
            capture="environment" 
            ref={fileInputRef}
            onChange={handlePhotoUpload}
            className="hidden" 
          />

          {!insight ? (
            <button 
              onClick={() => fileInputRef.current?.click()}
              className="w-full bg-krishna-600 hover:bg-krishna-500 text-white rounded-[2rem] p-8 shadow-soft flex flex-col items-center justify-center gap-4 transition-all duration-300 hover:scale-[1.02] active:scale-[0.98] border-b-8 border-krishna-800 group"
              disabled={analyzing}
            >
              <div className="w-20 h-20 rounded-full bg-white/20 flex items-center justify-center text-4xl group-hover:scale-110 transition-transform">
                {analyzing ? '🔄' : '📸'}
              </div>
              <div className="text-center">
                <div className="text-2xl font-display font-bold mb-1">
                  {analyzing ? 'Analyzing Crop...' : 'Take Daily Photo'}
                </div>
                <div className="text-sm opacity-90 font-medium">
                  {analyzing ? 'KrishiMitra is scanning for pests and growth...' : 'Get instant AI suggestions and health checks'}
                </div>
              </div>
            </button>
          ) : (
            <div className="w-full organic-card p-6 border-2 border-krishna-400 bg-krishna-50/50 dark:bg-krishna-900/20 animate-fade-in relative overflow-hidden">
               <div className="absolute top-0 left-0 w-1 h-full bg-krishna-500"></div>
               <div className="flex items-center gap-4 mb-3">
                 <div className="w-12 h-12 rounded-full bg-krishna-100 dark:bg-krishna-800 flex items-center justify-center text-2xl">✨</div>
                 <h3 className="text-xl font-bold font-display text-krishna-900 dark:text-sand-50">AI Diagnostic Complete</h3>
               </div>
               <p className="text-krishna-800 dark:text-sand-200 font-medium text-lg leading-snug">
                 {insight}
               </p>
               <button 
                 onClick={() => setInsight(null)}
                 className="mt-6 text-sm font-bold text-krishna-600 hover:text-krishna-500 transition-colors uppercase tracking-wider"
               >
                 Take Another Photo
               </button>
            </div>
          )}
        </section>

        {/* Timeline Journey */}
        <section className="mt-12 animate-slide-up" style={{animationDelay: '0.2s'}}>
          <h2 className="text-2xl font-display font-bold text-krishna-900 dark:text-sand-50 mb-6">Crop Journey Timeline</h2>
          
          <div className="relative border-l-2 border-krishna-200 dark:border-krishna-800 ml-6 pl-8 space-y-10">
            
            {/* Timeline Item 1 */}
            <div className="relative">
              <div className="absolute -left-[41px] top-1 w-5 h-5 rounded-full bg-krishna-500 border-4 border-sand-50 dark:border-[#111A13] shadow-sm"></div>
              <div className="text-sm font-bold text-krishna-500 uppercase tracking-widest mb-1">Yesterday</div>
              <div className="organic-card p-5 border-2 hover:border-krishna-300 transition-colors">
                <h4 className="font-bold text-lg text-krishna-900 dark:text-sand-50 mb-1">Fertilizer Application</h4>
                <p className="text-krishna-700/80 dark:text-sand-200/80 text-sm font-medium">Logged application of 50kg Urea per acre as suggested by the weather spray window.</p>
              </div>
            </div>

            {/* Timeline Item 2 */}
            <div className="relative">
              <div className="absolute -left-[41px] top-1 w-5 h-5 rounded-full bg-sand-300 dark:bg-krishna-800 border-4 border-sand-50 dark:border-[#111A13]"></div>
              <div className="text-sm font-bold text-krishna-700/50 dark:text-sand-200/40 uppercase tracking-widest mb-1">Day 30</div>
              <div className="organic-card p-5 border shadow-none bg-sand-50/50 dark:bg-krishna-950/50">
                <h4 className="font-bold text-lg text-krishna-900 dark:text-sand-50 mb-1">Weed Elimination</h4>
                <p className="text-krishna-700/80 dark:text-sand-200/80 text-sm font-medium">AI detected early weeds in photo. Manual weeding recommended and completed.</p>
              </div>
            </div>

            {/* Timeline Item 3 (Planted) */}
            <div className="relative">
              <div className="absolute -left-[41px] top-1 w-5 h-5 rounded-full bg-terracotta-500 border-4 border-sand-50 dark:border-[#111A13] shadow-sm"></div>
              <div className="text-sm font-bold text-terracotta-600 dark:text-terracotta-400 uppercase tracking-widest mb-1">Day 1</div>
              <div className="organic-card p-5 border hover:border-terracotta-300 transition-colors">
                <h4 className="font-bold text-lg text-krishna-900 dark:text-sand-50 mb-1">Seeds Planted</h4>
                <p className="text-krishna-700/80 dark:text-sand-200/80 text-sm font-medium">Planted BG-II Cotton seeds. Soil moisture was optimal (42%).</p>
              </div>
            </div>

          </div>
        </section>

      </main>
    </div>
  );
}
