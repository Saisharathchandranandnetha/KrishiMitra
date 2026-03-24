'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function ConsentPage(){
  const { language } = useAppStore();
  const[lang,setLang]=useState('en');const[text,setText]=useState<any>(null);const[accepted,setAccepted]=useState(false);
  useEffect(()=>{api2.consentText(lang).then(r=>r.data&&setText(r.data as any))},[lang]);
  const accept=()=>{api2.schemeAutoFill('consent','farmer1',lang);setAccepted(true)};
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-3xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🔒 {tr('consent_title',language)}</h1></div>
    <div className="flex gap-2 mb-6">{[['en','English'],['hi','हिंदी'],['te','తెలుగు'],['ta','தமிழ்'],['kn','ಕನ್ನಡ']].map(([c,l])=><button key={c} onClick={()=>setLang(c)} className={'px-4 py-2 rounded-lg text-sm '+(lang===c?'bg-green-600 text-white':'bg-gray-800 text-gray-300 border border-gray-700')}>{l}</button>)}</div>
    {text&&!accepted&&<div className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-4">
      <h2 className="text-lg font-bold text-white">{text.title}</h2>
      <p className="text-gray-300 text-sm leading-relaxed">{text.body}</p>
      <div className="bg-blue-500/10 border border-blue-500/20 rounded-lg p-3 text-xs text-blue-400">Under the Digital Personal Data Protection Act 2023 (DPDPA), you have the right to withdraw consent at any time. Your data will only be used for agricultural advisory purposes.</div>
      <div className="flex gap-3">
        <button onClick={accept} className="flex-1 bg-green-600 text-white py-3 rounded-xl font-semibold">{text.accept}</button>
        <button className="flex-1 bg-gray-800 text-gray-300 py-3 rounded-xl border border-gray-700">{text.decline}</button>
      </div>
    </div>}
    {accepted&&<div className="bg-green-500/10 border border-green-500/30 rounded-xl p-6 text-center"><div className="text-3xl mb-2">✅</div><div className="text-green-400 font-semibold">Consent Recorded</div><div className="text-gray-400 text-sm mt-1">Your data privacy preferences have been saved.</div></div>}
  </div>);
}
