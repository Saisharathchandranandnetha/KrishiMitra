import type { Metadata, Viewport } from 'next';
import { Fraunces, DM_Sans } from 'next/font/google';
import './globals.css';
import GoogleTranslate from '@/components/GoogleTranslate';

const fraunces = Fraunces({
  subsets: ['latin'],
  variable: '--font-fraunces',
  display: 'swap',
  axes: ['opsz', 'SOFT', 'WONK'],
});

const dmSans = DM_Sans({
  subsets: ['latin'],
  variable: '--font-dmsans',
  display: 'swap',
});

export const metadata: Metadata = {
  title: 'KrishiMitra - AI Agricultural Intelligence',
  description: 'AI-Powered Agricultural Intelligence Platform for Indian Farmers. Get crop diagnosis, weather advice, market prices, and government scheme guidance in your language.',
  keywords: ['agriculture', 'AI', 'farming', 'India', 'crop advisory', 'KrishiMitra'],
  authors: [{ name: 'KrishiMitra Team' }],
  manifest: '/manifest.json',
};

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  maximumScale: 1,
  themeColor: [
    { media: '(prefers-color-scheme: light)', color: '#F4F1EA' },
    { media: '(prefers-color-scheme: dark)', color: '#111A13' },
  ],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`dark ${fraunces.variable} ${dmSans.variable}`} suppressHydrationWarning>
      <body className="min-h-screen bg-[var(--bg-primary)] text-[var(--text-primary)] antialiased font-sans noise-bg flex flex-col">
        {children}
        <GoogleTranslate />
      </body>
    </html>
  );
}
