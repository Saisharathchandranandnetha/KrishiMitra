'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

export default function SuccessStoriesPage(){
  const { language } = useAppStore();
  const[data,setData]=useState<any[]>([]);
  useEffect(()=>{api2.successStories().then(r=>r.data&&setData(r.data as any[]))},[]);
  return(<div className="min-h-screen bg-gray-950 p-6 max-w-4xl mx-auto">
    <div className="flex items-center gap-3 mb-6"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-xl font-bold text-white">🌾 {tr('success_title',language)}</h1></div>
    <div className="space-y-4">
      {data.map((s:any,i:number)=><div key={i} className="bg-gray-900 border border-gray-800 rounded-xl p-5 hover:border-green-500/30 transition-colors">
        <div className="flex items-center gap-3 mb-3"><div className="w-10 h-10 bg-green-600 rounded-full flex items-center justify-center text-white font-bold">{s.farmer?.[0]}</div><div><div className="text-white font-semibold">{s.farmer}</div><div className="text-xs text-gray-500">{s.district} · {s.crop} · {s.season}</div></div></div>
        <p className="text-gray-300 text-sm leading-relaxed">{s.benefit}</p>
      </div>)}
    </div>
  </div>);
}
