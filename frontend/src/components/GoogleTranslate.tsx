'use client';

import { useEffect, useState } from 'react';
import { useAppStore } from '@/stores/appStore';

export default function GoogleTranslate() {
  const { language } = useAppStore();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);

    // Initialize Google Translate
    (window as any).googleTranslateElementInit = () => {
      new (window as any).google.translate.TranslateElement(
        { pageLanguage: 'en', autoDisplay: false },
        'google_translate_element'
      );
    };

    // Add script tag if it doesn't exist
    if (!document.getElementById('google-translate-script')) {
      const script = document.createElement('script');
      script.id = 'google-translate-script';
      script.src = '//translate.google.com/translate_a/element.js?cb=googleTranslateElementInit';
      script.async = true;
      document.body.appendChild(script);
    }
  }, []);

  useEffect(() => {
    if (!mounted) return;

    // MutationObserver to aggressive hide the injected iframe banner and fix layout shifting
    // as Google Translate sometimes forces inline styles that bypass CSS
    const observer = new MutationObserver(() => {
      const banner = document.querySelector('.goog-te-banner-frame') as HTMLElement;
      if (banner && banner.style.display !== 'none') {
        banner.style.display = 'none';
        banner.style.visibility = 'hidden';
      }
      
      const tooltip = document.getElementById('goog-gt-tt') as HTMLElement;
      if (tooltip && tooltip.style.display !== 'none') {
        tooltip.style.display = 'none';
      }

      // Google Translate often forcefully sets top: 40px on the body directly via inline styles
      if (document.body.style.top && document.body.style.top !== '0px') {
        document.body.style.top = '0px';
      }
    });

    observer.observe(document.body, { 
      childList: true, 
      subtree: true, 
      attributes: true, 
      attributeFilter: ['style'] 
    });

    // Timeout is needed to ensure script has fully initialized the DOM elements
    const triggerTranslation = () => {
      const select = document.querySelector('.goog-te-combo') as HTMLSelectElement;
      
      if (select) {
        if (select.value === language) return;
        select.value = language;
        select.dispatchEvent(new Event('change'));
      } else {
        // Keep retrying if the combo box hasn't rendered yet
        setTimeout(triggerTranslation, 500);
      }
    };

    triggerTranslation();

    return () => observer.disconnect();
  }, [language, mounted]);

  return (
    <>
      <div id="google_translate_element" className="hidden"></div>
      <style dangerouslySetInnerHTML={{__html: `
        .goog-te-banner-frame { display: none !important; visibility: hidden !important; }
        .skiptranslate > iframe.goog-te-banner-frame { display: none !important; }
        body { top: 0 !important; margin-top: 0 !important; position: static !important; }
        html { top: 0 !important; margin-top: 0 !important; }
      `}} />
    </>
  );
}
