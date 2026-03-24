'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function CostDashboardPage(){
  const { language } = useAppStore();
  const[data,setData]=useState<any>(null);
  useEffect(()=>{api2.costDashboard().then(r=>r.data&&setData(r.data as any))},[]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-5xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">💰 {tr('cost_title',language)}</h1></div>
    {data?<div className="space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {[['Total Cost','₹'+data.total_cost_inr,'text-green-400'],['LLM Queries',data.llm?.total_queries||0,'text-blue-400'],['Avg Cost/Query','₹'+(data.llm?.avg_cost_per_query||0),'text-yellow-400'],['Voice Cost','₹'+(data.voice?.total_cost_inr||0),'text-purple-400']].map(([l,v,c])=>
          <div key={l} className="bg-gray-900 border border-gray-800 rounded-xl p-4"><div className={'text-2xl font-bold '+c}>{v}</div><div className="text-xs text-gray-500">{l}</div></div>
        )}
      </div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
        <h3 className="font-semibold text-white mb-3">Budget Tracker</h3>
        <div className="w-full bg-gray-800 rounded-full h-4 mb-2"><div className="bg-green-500 h-4 rounded-full transition-all" style={{width:`${Math.min((data.total_cost_inr/1000)*100,100)}%`}}/></div>
        <div className="flex justify-between text-xs"><span className="text-gray-500">₹0</span><span className="text-green-400">₹{data.total_cost_inr} used</span><span className="text-gray-500">₹1,000 budget</span></div>
      </div>
      <div className="grid md:grid-cols-2 gap-4">
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">Cost by Provider</h3>
          {Object.entries(data.llm?.by_provider||{}).map(([k,v]:any)=><div key={k} className="flex justify-between py-1 text-sm"><span className="text-gray-400">{k}</span><span className="text-white">₹{v}</span></div>)}
          {Object.keys(data.llm?.by_provider||{}).length===0&&<div className="text-gray-600 text-xs">No queries yet</div>}
        </div>
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">Cost by Model</h3>
          {Object.entries(data.llm?.by_model||{}).map(([k,v]:any)=><div key={k} className="flex justify-between py-1 text-sm"><span className="text-gray-400">{k}</span><span className="text-white">₹{v}</span></div>)}
          {Object.keys(data.llm?.by_model||{}).length===0&&<div className="text-gray-600 text-xs">No queries yet</div>}
        </div>
      </div>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-5"><h3 className="font-semibold text-white mb-3">Voice Budget</h3>
        <div className="grid grid-cols-3 gap-3 text-sm"><div><span className="text-gray-500">Calls:</span> <span className="text-white">{data.voice?.total_calls||0}</span></div><div><span className="text-gray-500">Used:</span> <span className="text-yellow-400">₹{data.voice?.total_cost_inr||0}</span></div><div><span className="text-gray-500">Remaining:</span> <span className="text-green-400">₹{data.voice?.budget_remaining_inr||1000}</span></div></div>
      </div>
    </div>:<div className="text-gray-500 text-center py-20">Loading cost data...</div>}
  </div>);
}
