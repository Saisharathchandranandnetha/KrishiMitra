'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function SettingsPage(){
  const { language } = useAppStore();
  const[data,setData]=useState<any>(null);const[chain,setChain]=useState<any>(null);const[stories,setStories]=useState<any[]>([]);const[proverbs,setProverbs]=useState<any[]>([]);
  useEffect(()=>{api2.comparePlatforms().then(r=>r.data&&setData(r.data as any));api2.fallbackChain().then(r=>r.data&&setChain(r.data as any));api2.successStories().then(r=>r.data&&setStories(r.data as any));api2.proverbs('te').then(r=>r.data&&setProverbs(r.data as any))},[]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-5xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">⚙️ Platform Info</h1></div>
    {data&&<div className="space-y-6">
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">KrishiMitra vs Competitors</h3>
        <div className="overflow-x-auto"><table className="w-full text-xs"><thead><tr className="text-gray-500 border-b border-gray-800"><th className="p-2 text-left">Feature</th><th className="p-2 text-center text-green-400">KrishiMitra</th>{data.competitors?.map((c:any)=><th key={c.name} className="p-2 text-center">{c.name}</th>)}</tr></thead>
        <tbody>{['multi_agent','compliance_guardrails','voice_io','audit_trail','offline'].map(f=><tr key={f} className="border-b border-gray-800/50"><td className="p-2 capitalize text-gray-300">{f.replace(/_/g,' ')}</td><td className="p-2 text-center">{data.krishimitra[f]?'✅':'❌'}</td>{data.competitors?.map((c:any)=><td key={c.name} className="p-2 text-center">{c[f]?'✅':'❌'}</td>)}</tr>)}</tbody></table></div></div>
      {chain&&<div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">🔗 LLM Fallback Chain</h3>{chain.chain?.map((p:any)=><div key={p.order} className="flex items-center gap-3 py-2 border-b border-gray-800/50 last:border-0"><span className="w-6 h-6 rounded-full bg-green-500/20 text-green-400 text-xs flex items-center justify-center">{p.order}</span><div><span className="text-sm text-white">{p.provider}</span><span className="text-xs text-gray-500 ml-2">{p.model}</span></div><span className="ml-auto text-xs text-gray-500">{p.status}</span></div>)}</div>}
      {stories.length>0&&<div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">🌟 Farmer Success Stories</h3>{stories.map((s:any,i:number)=><div key={i} className="py-3 border-b border-gray-800/50 last:border-0"><div className="text-sm text-white font-medium">{s.farmer} • {s.district}</div><div className="text-xs text-gray-400 mt-1">{s.benefit}</div></div>)}</div>}
      {proverbs.length>0&&<div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">🌦️ Weather Proverbs</h3>{proverbs.map((p:any,i:number)=><div key={i} className="py-2"><div className="text-sm text-yellow-400">{p.proverb}</div><div className="text-xs text-gray-400">{p.meaning} → {p.farming_tip}</div></div>)}</div>}
    </div>}
  </div>);
}