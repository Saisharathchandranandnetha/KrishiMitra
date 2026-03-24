'use client';
import { useAppStore } from '@/stores/appStore';
import { t as tr } from '@/i18n/translations';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import { api2 } from '@/lib/api';

const TOOLS = [
  {href:'crop-calendar',icon:'📅',title:'Crop Calendar',desc:'Week-by-week activities and costs'},
  {href:'fertilizer',icon:'🧪',title:'Fertilizer Calculator',desc:'NPK by crop, soil, stage'},
  {href:'seeds',icon:'🌱',title:'Seed Varieties',desc:'Best varieties for your area'},
  {href:'yield',icon:'📈',title:'Yield Prediction',desc:'Estimate harvest and revenue'},
  {href:'compare',icon:'⚖️',title:'Crop Comparison',desc:'Side-by-side profit comparison'},
  {href:'irrigation',icon:'💧',title:'Irrigation Scheduler',desc:'When and how much water'},
  {href:'harvest',icon:'🌾',title:'Harvest Timing',desc:'Optimal harvest date'},
  {href:'post-harvest',icon:'📦',title:'Post-Harvest Guide',desc:'Storage and preservation'},
  {href:'msp',icon:'💰',title:'MSP Rates',desc:'28 commodity support prices'},
];
export default function ToolsPage() {
  const { language } = useAppStore();
  return (<div className="min-h-screen bg-gray-950 p-6 max-w-6xl mx-auto">
    <div className="flex items-center gap-3 mb-8"><Link href="/" className="text-gray-500 hover:text-white text-lg">←</Link><h1 className="text-2xl font-bold text-white">🧰 Farm Tools</h1></div>
    <div className="grid md:grid-cols-3 gap-4">{TOOLS.map((t,i)=>(
      <Link key={t.href} href={'/tools/'+t.href} className="bg-gray-900 border border-gray-800 rounded-2xl p-5 hover:border-green-500/40 transition-all">
        <div className="text-3xl mb-2">{t.icon}</div><h3 className="font-semibold text-white">{t.title}</h3><p className="text-xs text-gray-400 mt-1">{t.desc}</p>
      </Link>))}</div>
  </div>);
}