import type { Metadata, Viewport } from 'next';
import './globals.css';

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
    { media: '(prefers-color-scheme: light)', color: '#ffffff' },
    { media: '(prefers-color-scheme: dark)', color: '#0a0f1a' },
  ],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark" suppressHydrationWarning>
      <body className="min-h-screen bg-[var(--bg-primary)] text-[var(--text-primary)] antialiased">
        {children}
      </body>
    </html>
  );
}
