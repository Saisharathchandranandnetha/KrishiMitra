'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api } from '@/lib/api';

export default function CommunityPage(){
  const { language } = useAppStore();
  const[qs,setQs]=useState<any[]>([]);const[q,setQ]=useState('');const[posting,setPosting]=useState(false);
  const load=()=>{api.getQuestions().then(r=>{const d=r.data;if(Array.isArray(d))setQs(d);else setQs([])})};
  useEffect(()=>{load()},[]);
  const post=async()=>{if(!q.trim())return;setPosting(true);await api.askQuestion({question:q,user_id:'farmer1',crop:'general'});setQ('');load();setPosting(false)};
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">👥 {tr('community_title',language)||'Community Q&A'} ({qs.length})</h1></div>
    <div className="flex gap-2 mb-6"><input className="flex-1 bg-gray-800 border border-gray-700 rounded-lg p-2 text-sm text-white" placeholder="Ask a question..." value={q} onChange={e=>setQ(e.target.value)} onKeyDown={e=>e.key==='Enter'&&post()}/><button onClick={post} disabled={posting} className="bg-green-600 text-white px-4 py-2 rounded-lg text-sm disabled:opacity-50">{posting?'Posting...':'Ask'}</button></div>
    {qs.length===0?<div className="bg-gray-900 border border-gray-800 rounded-xl p-10 text-center"><div className="text-3xl mb-3">💬</div><div className="text-gray-400">No questions yet. Be the first to ask!</div></div>
    :<div className="space-y-3">{qs.map((q:any,i:number)=><div key={i} className="bg-gray-900 border border-gray-800 rounded-xl p-5">
      <div className="text-sm text-white font-semibold">{q.question}</div>
      {q.answer&&<div className="text-sm text-gray-300 mt-2 pl-3 border-l-2 border-green-500">{q.answer}</div>}
      <div className="text-xs text-gray-500 mt-2">{q.user_id||'Anonymous'} • {q.crop||''} • {q.timestamp||''}</div>
    </div>)}</div>}
  </div>);
}
