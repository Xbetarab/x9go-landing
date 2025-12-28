import { useState, useEffect, useRef } from 'react'
import { Copy, Check, Download, UserPlus, Gift, Zap } from 'lucide-react'
import './App.css'

const TelegramIcon = ({ className }: { className?: string }) => (
  <svg className={className} viewBox="0 0 24 24" fill="currentColor">
    <path d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/>
  </svg>
)

const useInView = (options = {}) => {
  const ref = useRef<HTMLDivElement>(null)
  const [isVisible, setIsVisible] = useState(false)

  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        setIsVisible(true)
        observer.unobserve(entry.target)
      }
    }, { rootMargin: '0px 0px -10% 0px', ...options })

    if (ref.current) observer.observe(ref.current)
    return () => observer.disconnect()
  }, [])

  return { ref, isVisible }
}

const AnimatedSection = ({ children, delay = 0 }: { children: React.ReactNode; delay?: number }) => {
  const { ref, isVisible } = useInView()
  return (
    <div
      ref={ref}
      className={`fade-in-up ${isVisible ? 'visible' : ''}`}
      style={{ transitionDelay: `${delay}ms` }}
    >
      {children}
    </div>
  )
}

const GeometricBackground = () => (
  <div className="absolute inset-0 overflow-hidden pointer-events-none">
    <div className="geo-shape geo-1 top-20 right-10 w-32 h-32 border-2 border-cyan-400 rotate-45" />
    <div className="geo-shape geo-2 top-40 left-20 w-24 h-24 border-2 border-cyan-500 rounded-full" />
    <div className="geo-shape geo-3 bottom-32 right-1/4 w-40 h-40 border border-cyan-300" style={{ clipPath: 'polygon(50% 0%, 100% 100%, 0% 100%)' }} />
    <div className="geo-shape geo-4 top-1/3 left-1/3 w-20 h-20 border-2 border-cyan-400 rotate-12" />
    <div className="geo-shape geo-5 bottom-20 left-10 w-28 h-28 border border-cyan-500 rounded-lg rotate-45" />
    <div className="absolute top-1/4 right-1/4 w-96 h-96 bg-cyan-500/5 rounded-full blur-3xl" />
    <div className="absolute bottom-1/4 left-1/4 w-96 h-96 bg-green-500/5 rounded-full blur-3xl" />
  </div>
)

function App() {
  const [copied, setCopied] = useState(false)

  const copyPromoCode = () => {
    navigator.clipboard.writeText('x9go')
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="min-h-screen text-white">
      {/* Floating Telegram Button */}
      <a
        href="https://t.me/x9gobet"
        target="_blank"
        rel="noopener noreferrer"
        className="fixed bottom-6 left-6 z-50 flex items-center gap-2 glass text-white px-4 py-3 rounded-full electric-glow transition-all duration-300 hover:scale-105"
      >
        <TelegramIcon className="w-5 h-5" />
        <span className="text-sm font-bold">انضم لقناة التوقعات المجانية</span>
      </a>

      {/* Hero Section */}
      <section className="relative min-h-screen flex items-center justify-center px-4 py-20 overflow-hidden">
        <GeometricBackground />
        
        <div className="relative z-10 text-center max-w-4xl mx-auto">
          {/* Live Signal Badge */}
          <AnimatedSection>
            <div className="inline-flex items-center gap-3 glass px-6 py-3 rounded-full mb-8">
              <div className="live-dot" />
              <span className="text-cyan-400 font-bold">التوقعات المباشرة</span>
              <Zap className="w-4 h-4 text-green-400" />
            </div>
          </AnimatedSection>

          {/* Logo/Brand */}
          <AnimatedSection delay={100}>
            <div className="mb-8">
              <h1 className="text-6xl md:text-8xl font-black text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 via-cyan-300 to-green-400 drop-shadow-2xl">
                X9GO
              </h1>
              <div className="h-1 w-32 mx-auto mt-4 bg-gradient-to-r from-cyan-400 to-green-400 rounded-full" />
            </div>
          </AnimatedSection>

          {/* Main Headline */}
          <AnimatedSection delay={200}>
            <h2 className="text-3xl md:text-5xl font-bold mb-4 text-white leading-tight">
              ملك التحليلات الرياضية
            </h2>
          </AnimatedSection>

          {/* Demarlon Badge */}
          <AnimatedSection delay={250}>
            <p className="text-cyan-400 text-lg mb-6">
              تحليلات حصرية بواسطة <span className="font-black text-green-400">Demarlon</span> - خبير المراهنات
            </p>
          </AnimatedSection>
          
          {/* Subheadline */}
          <AnimatedSection delay={300}>
            <p className="text-xl md:text-2xl text-gray-300 mb-10 leading-relaxed">
              انضم إلى النخبة واحصل على توقعات بدقة تصل إلى{' '}
              <span className="text-green-400 font-black text-3xl">90%</span>
            </p>
          </AnimatedSection>

          {/* CTA Buttons */}
          <AnimatedSection delay={400}>
            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
              <a
                href="https://1xiraq.wuaze.com/go.php?link=Xbetland"
                target="_blank"
                rel="noopener noreferrer"
                className="pulse-cta px-8 py-4 bg-gradient-to-r from-green-500 to-green-600 hover:from-green-400 hover:to-green-500 text-black font-bold text-lg rounded-xl transition-all duration-300 hover:scale-105 w-full sm:w-auto"
              >
                <span className="flex items-center justify-center gap-2">
                  <UserPlus className="w-5 h-5" />
                  سجل الآن وابدأ الربح
                </span>
              </a>
              
              <a
                href="https://1xiraq.wuaze.com/go.php?link=download"
                target="_blank"
                rel="noopener noreferrer"
                className="glass electric-glow px-8 py-4 text-cyan-400 hover:text-white font-bold text-lg rounded-xl transition-all duration-300 hover:scale-105 w-full sm:w-auto"
              >
                <span className="flex items-center justify-center gap-2">
                  <Download className="w-5 h-5" />
                  تحميل تطبيق 1XBET
                </span>
              </a>
            </div>
          </AnimatedSection>
        </div>
      </section>

      {/* How to Start Section */}
      <section className="py-20 px-4 relative">
        <div className="max-w-6xl mx-auto">
          <AnimatedSection>
            <h2 className="text-3xl md:text-4xl font-bold text-center mb-4 text-white">
              كيف تبدأ؟
            </h2>
            <p className="text-cyan-400 text-center mb-12 text-lg">
              ثلاث خطوات بسيطة للبدء في الربح
            </p>
          </AnimatedSection>

          <div className="grid md:grid-cols-3 gap-8">
            {/* Step 1 */}
            <AnimatedSection delay={100}>
              <div className="glass-card p-8 rounded-2xl hover:scale-105 transition-all duration-300 h-full">
                <div className="w-16 h-16 bg-gradient-to-r from-cyan-500 to-cyan-600 neon-glow rounded-full flex items-center justify-center mb-6 mx-auto">
                  <span className="text-2xl font-black text-white">1</span>
                </div>
                <h3 className="text-xl font-bold text-cyan-400 mb-3 text-center">سجل عبر الرابط</h3>
                <p className="text-gray-400 text-center">أنشئ حسابك الجديد عبر الرابط الخاص بنا للحصول على المكافآت</p>
                <div className="mt-6 flex justify-center">
                  <UserPlus className="w-8 h-8 text-cyan-500/50" />
                </div>
              </div>
            </AnimatedSection>

            {/* Step 2 */}
            <AnimatedSection delay={200}>
              <div className="glass-card p-8 rounded-2xl hover:scale-105 transition-all duration-300 h-full">
                <div className="w-16 h-16 bg-gradient-to-r from-cyan-500 to-cyan-600 neon-glow rounded-full flex items-center justify-center mb-6 mx-auto">
                  <span className="text-2xl font-black text-white">2</span>
                </div>
                <h3 className="text-xl font-bold text-cyan-400 mb-3 text-center">حمل التطبيق</h3>
                <p className="text-gray-400 text-center">قم بتحميل تطبيق 1XBET على هاتفك للوصول السريع</p>
                <div className="mt-6 flex justify-center">
                  <Download className="w-8 h-8 text-cyan-500/50" />
                </div>
              </div>
            </AnimatedSection>

            {/* Step 3 */}
            <AnimatedSection delay={300}>
              <div className="glass-card p-8 rounded-2xl hover:scale-105 transition-all duration-300 h-full">
                <div className="w-16 h-16 bg-gradient-to-r from-green-500 to-green-600 neon-glow rounded-full flex items-center justify-center mb-6 mx-auto">
                  <span className="text-2xl font-black text-white">3</span>
                </div>
                <h3 className="text-xl font-bold text-green-400 mb-3 text-center">استخدم الرمز الترويجي</h3>
                <p className="text-gray-400 text-center">أدخل الرمز الترويجي واحصل على بونص 300% على إيداعك الأول</p>
                <div className="mt-6 flex justify-center">
                  <Gift className="w-8 h-8 text-green-500/50" />
                </div>
              </div>
            </AnimatedSection>
          </div>
        </div>
      </section>

      {/* Promo Code Section */}
      <section className="py-20 px-4 relative">
        <div className="max-w-4xl mx-auto">
          <AnimatedSection>
            <div className="glass-card p-8 md:p-12 rounded-3xl neon-glow">
              <div className="text-center">
                <Gift className="w-16 h-16 text-green-400 mx-auto mb-6" />
                <h2 className="text-2xl md:text-3xl font-bold text-white mb-4">
                  احصل على بونص <span className="text-green-400">300%</span>
                </h2>
                <p className="text-cyan-400 mb-8 text-lg">
                  استخدم الرمز الترويجي الحصري عند التسجيل
                </p>

                {/* Promo Code Box */}
                <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
                  <div className="glass px-8 py-4 rounded-xl electric-glow">
                    <span className="text-3xl md:text-4xl font-black text-cyan-400 tracking-widest">
                      x9go
                    </span>
                  </div>
                  <button
                    onClick={copyPromoCode}
                    className={`flex items-center gap-2 px-6 py-4 rounded-xl font-bold text-lg transition-all duration-300 ${
                      copied
                        ? 'bg-green-500 text-white neon-glow'
                        : 'bg-gradient-to-r from-green-500 to-green-600 text-black hover:from-green-400 hover:to-green-500 pulse-cta'
                    }`}
                  >
                    {copied ? (
                      <>
                        <Check className="w-5 h-5" />
                        تم النسخ!
                      </>
                    ) : (
                      <>
                        <Copy className="w-5 h-5" />
                        انسخ الرمز
                      </>
                    )}
                  </button>
                </div>
              </div>
            </div>
          </AnimatedSection>
        </div>
      </section>

      {/* Final CTA Section */}
      <section className="py-20 px-4 relative">
        <div className="max-w-4xl mx-auto text-center">
          <AnimatedSection>
            <h2 className="text-3xl md:text-4xl font-bold text-white mb-6">
              جاهز للبدء في الربح؟
            </h2>
            <p className="text-cyan-400 text-lg mb-10">
              انضم الآن إلى آلاف الأعضاء الرابحين مع تحليلات <span className="text-green-400 font-bold">Demarlon</span>
            </p>
          </AnimatedSection>

          <AnimatedSection delay={100}>
            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
              <a
                href="https://1xiraq.wuaze.com/go.php?link=Xbetland"
                target="_blank"
                rel="noopener noreferrer"
                className="pulse-cta px-10 py-5 bg-gradient-to-r from-green-500 to-green-600 hover:from-green-400 hover:to-green-500 text-black font-bold text-xl rounded-xl transition-all duration-300 hover:scale-105 w-full sm:w-auto"
              >
                <span className="flex items-center justify-center gap-2">
                  <UserPlus className="w-6 h-6" />
                  سجل الآن وابدأ الربح
                </span>
              </a>
              
              <a
                href="https://t.me/x9gobet"
                target="_blank"
                rel="noopener noreferrer"
                className="glass electric-glow px-10 py-5 text-cyan-400 hover:text-white font-bold text-xl rounded-xl transition-all duration-300 hover:scale-105 w-full sm:w-auto"
              >
                <span className="flex items-center justify-center gap-2">
                  <TelegramIcon className="w-6 h-6" />
                  انضم لقناة التيليجرام
                </span>
              </a>
            </div>
          </AnimatedSection>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-8 px-4 glass border-t border-cyan-500/20">
        <div className="max-w-6xl mx-auto text-center">
          <p className="text-2xl font-black text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-green-400 mb-4">
            X9GO
          </p>
          <p className="text-cyan-400/50 text-sm mb-2">
            تحليلات حصرية بواسطة Demarlon
          </p>
          <p className="text-gray-500 text-sm">
            جميع الحقوق محفوظة © 2024
          </p>
        </div>
      </footer>
    </div>
  )
}

export default App
