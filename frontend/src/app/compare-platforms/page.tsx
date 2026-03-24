'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function ComparePlatformsPage(){
  const { language } = useAppStore();
  const[data,setData]=useState<any>(null);
  useEffect(()=>{api2.comparePlatforms().then(r=>r.data&&setData(r.data as any))},[]);
  const Check=({v}:{v:boolean})=>v?<span className="text-green-400">✅</span>:<span className="text-red-400">❌</span>;
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-6xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">⚔️ {tr('compare_title',language)}</h1></div>
    {data?<div className="space-y-6">
      <div className="bg-gray-900 border border-gray-800 rounded-xl overflow-x-auto">
        <table className="w-full text-sm">
          <thead><tr className="border-b border-gray-800 text-gray-400 text-xs">
            <th className="text-left p-3">Feature</th><th className="p-3 text-center bg-green-500/10 text-green-400">KrishiMitra</th>
            {data.competitors?.map((c:any)=><th key={c.name} className="p-3 text-center">{c.name}</th>)}
          </tr></thead>
          <tbody>
            {['multi_agent','compliance_guardrails','voice_io','audit_trail','offline'].map(feat=>
              <tr key={feat} className="border-b border-gray-800/50">
                <td className="p-3 text-gray-300 capitalize">{feat.replace(/_/g,' ')}</td>
                <td className="p-3 text-center bg-green-500/5"><Check v={data.krishimitra?.[feat]}/></td>
                {data.competitors?.map((c:any)=><td key={c.name} className="p-3 text-center"><Check v={c[feat]}/></td>)}
              </tr>
            )}
            <tr className="border-b border-gray-800/50">
              <td className="p-3 text-gray-300">Languages</td>
              <td className="p-3 text-center bg-green-500/5 text-green-400 font-bold">{data.krishimitra?.languages}</td>
              {data.competitors?.map((c:any)=><td key={c.name} className="p-3 text-center text-gray-400">{c.languages}</td>)}
            </tr>
            <tr className="border-b border-gray-800/50">
              <td className="p-3 text-gray-300">Cost</td>
              <td className="p-3 text-center bg-green-500/5 text-green-400 font-bold">{data.krishimitra?.cost}</td>
              {data.competitors?.map((c:any)=><td key={c.name} className="p-3 text-center text-gray-400">{c.cost}</td>)}
            </tr>
          </tbody>
        </table>
      </div>
      <div className="bg-gray-900 border border-green-500/30 rounded-xl p-5">
        <h3 className="font-semibold text-green-400 mb-3">🏆 KrishiMitra Differentiators</h3>
        <div className="space-y-2">{data.differentiators?.map((d:string,i:number)=><div key={i} className="flex gap-2 text-sm"><span className="text-green-400">•</span><span className="text-gray-300">{d}</span></div>)}</div>
      </div>
    </div>:<div className="text-gray-500 text-center py-20">Loading comparison data...</div>}
  </div>);
}
