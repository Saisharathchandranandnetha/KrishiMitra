'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function ProverbsPage(){
  const { language } = useAppStore();
  const[lang,setLang]=useState('te');const[data,setData]=useState<any[]>([]);
  useEffect(()=>{api2.proverbs(lang).then(r=>r.data&&setData(r.data as any[]))},[lang]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🌤️ {tr('proverbs_title',language)}</h1></div>
    <div className="flex gap-2 mb-6">{[['te','తెలుగు'],['hi','हिंदी'],['en','English']].map(([c,l])=><button key={c} onClick={()=>setLang(c)} className={'px-4 py-2 rounded-lg text-sm '+(lang===c?'bg-green-600 text-white':'bg-gray-800 text-gray-300 border border-gray-700')}>{l}</button>)}</div>
    <div className="space-y-4">{data.map((p:any,i:number)=><div key={i} className="bg-gray-900 border border-gray-800 rounded-xl p-5">
      <div className="text-xl text-yellow-400 mb-2">{p.proverb}</div>
      <div className="text-sm text-gray-300 mb-2">{p.meaning}</div>
      <div className="bg-green-500/10 border border-green-500/20 rounded-lg p-3 text-xs text-green-400">🌾 Farming Tip: {p.farming_tip}</div>
    </div>)}</div>
  </div>);
}
