'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function AdminPage(){
  const { language } = useAppStore();
  const[data,setData]=useState<any>(null);
  useEffect(()=>{api2.adminAnalytics().then(r=>r.data&&setData(r.data as any))},[]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-5xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">📊 {tr('admin_title',language)}</h1></div>
    {data&&<div className="space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">{[['Endpoints',data.system?.endpoints,'text-green-400'],['Agents',data.system?.agents,'text-blue-400'],['Features',data.system?.features,'text-purple-400'],['Queries',data.usage?.total_queries,'text-yellow-400']].map(([l,v,c])=><div key={l} className="bg-gray-900 border border-gray-800 rounded-xl p-4"><div className={'text-2xl font-bold '+c}>{v}</div><div className="text-xs text-gray-500">{l}</div></div>)}</div>
      <div className="grid md:grid-cols-2 gap-4">
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">💰 Cost Summary</h3><div className="text-2xl font-bold text-green-400">₹{data.costs?.total_cost_inr||0}</div><div className="text-xs text-gray-400">Total queries: {data.costs?.total_queries||0}</div></div>
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">🎙️ Voice Usage</h3><div className="text-2xl font-bold text-blue-400">₹{data.voice?.total_cost_inr||0}</div><div className="text-xs text-gray-400">Calls: {data.voice?.total_calls||0} | Budget: ₹{data.voice?.budget_remaining_inr||1000} remaining</div></div>
      </div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">🛡️ Security</h3><div className="grid grid-cols-4 gap-2 text-xs">{Object.entries(data.security?.owasp_compliance||{}).map(([k,v]:any)=><div key={k} className="flex justify-between"><span className="text-gray-400">{k}</span><span className="text-green-400">{v}</span></div>)}</div></div>
    </div>}
  </div>);
}