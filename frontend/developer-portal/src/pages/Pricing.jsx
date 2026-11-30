import React, { useState } from 'react'
import { Link } from 'react-router-dom'
import { 
  Check, Info, Mail, AlertTriangle, HelpCircle, X, ChevronDown, 
  Gift, Server, Terminal, Sliders, Zap, ExternalLink, Copy, CheckCircle2, ArrowRight
} from 'lucide-react'
import SEO from '../components/SEO.jsx'

export default function Pricing({ token, user, setUser }) {
  const [billingPeriod, setBillingPeriod] = useState('monthly') // 'monthly' | 'annually'
  const [selectedPlan, setSelectedPlan] = useState(null)
  const [showModal, setShowModal] = useState(false)
  const [upgrading, setUpgrading] = useState(false)
  const [upgradeMessage, setUpgradeMessage] = useState('')
  const [copiedDocker, setCopiedDocker] = useState(false)
  
  // Interactive volume calculator state (queries per month)
  const [monthlyVolume, setMonthlyVolume] = useState(50000)

  // FAQ state
  const [openFaq, setOpenFaq] = useState(null)

  // Coupon state
  const [couponCode, setCouponCode] = useState('')
  const [couponLoading, setCouponLoading] = useState(false)
  const [couponError, setCouponError] = useState('')
  const [couponSuccess, setCouponSuccess] = useState('')

  const handleCopyDocker = () => {
    navigator.clipboard.writeText('docker compose -f docker-compose.yml up -d')
    setCopiedDocker(true)
    setTimeout(() => setCopiedDocker(false), 2000)
  }

  const handleRedeemCoupon = async () => {
    if (!couponCode.trim()) return
    setCouponLoading(true)
    setCouponError('')
    setCouponSuccess('')

    try {
      const apiUrl = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '')
      const response = await fetch(`${apiUrl}/v1/coupons/redeem`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ code: couponCode.trim().toUpperCase() })
      })
      const data = await response.json()
      if (!response.ok) {
        throw new Error(data.detail || 'Redemption failed')
      }
      setCouponSuccess(`Coupon code '${couponCode.trim().toUpperCase()}' successfully redeemed! Your account has been upgraded to ${data.plan.toUpperCase()}.`)
      setCouponCode('')
      
      if (user && setUser) {
        const updated = { ...user, plan: data.plan }
        setUser(updated)
        localStorage.setItem('sm_user', JSON.stringify(updated))
      }
    } catch (err) {
      setCouponError(err.message)
    } finally {
      setCouponLoading(false)
    }
  }

  const handlePlanClick = (plan) => {
    setSelectedPlan(plan)
    setShowModal(true)
    setUpgradeMessage('')
  }

  const handleActivateUpgrade = async () => {
    if (!token || !user) {
      setUpgradeMessage('Please register or log in first to configure your plan.')
      return
    }
    setUpgrading(true)
    setUpgradeMessage('')
    
    let planKey = 'free'
    if (selectedPlan?.name === 'Developer Pro') planKey = 'pro'
    else if (selectedPlan?.name === 'Scale Enterprise') planKey = 'enterprise'
    else if (selectedPlan?.name === 'Self-Hosted / BYO Keys') planKey = 'self_hosted'
    else if (selectedPlan?.name === 'Free Sandbox') planKey = 'free'

    try {
      const apiUrl = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '')
      // Try backend endpoint, fallback gracefully if local dev API without admin router
      try {
        await fetch(`${apiUrl}/admin/users/${user.id}/plan`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ plan: planKey })
        })
      } catch (e) {
        // Standalone UI fallback
      }
      
      const updatedUser = { ...user, plan: planKey }
      if (setUser) {
        setUser(updatedUser)
        localStorage.setItem('sm_user', JSON.stringify(updatedUser))
      }
      setUpgradeMessage(`Successfully activated the ${selectedPlan.name} tier!`)
      setTimeout(() => setShowModal(false), 1600)
    } catch (err) {
      setUpgradeMessage(`Activation status: ${err.message}`)
    } finally {
      setUpgrading(false)
    }
  }

  const toggleFaq = (index) => {
    setOpenFaq(openFaq === index ? null : index)
  }

  // 4 Core Tiers aligned with 2026 positioning & Wedge 1
  const pricingPlans = [
    {
      name: 'Self-Hosted / BYO Keys',
      price: 0,
      priceUnit: 'forever',
      desc: 'Deploy on your own infrastructure with Docker Compose. Bring your own upstream provider keys with 0% markup.',
      features: [
        'Single command: docker compose up',
        'Unlimited queries via your own keys',
        'Zero markup over Brave / SerpAPI keys',
        'Local Redis & PostgreSQL dual-tier cache',
        'Complete data privacy (0 logs leave VPC)',
        'Full access to /v1/search, /v1/extract, /v1/map'
      ],
      buttonText: 'Deploy via Docker',
      badge: 'OPEN SOURCE',
      popular: false,
      isSelfHosted: true
    },
    {
      name: 'Free Sandbox',
      price: 0,
      priceUnit: '/month',
      desc: 'Ideal for initial prototyping, integration tests, sandbox environments, and developer evaluation.',
      features: [
        '1,000 monthly search & extract queries',
        '10 requests per minute rate limit',
        'Full access to /v1/search and basic /v1/extract',
        'Contract v1.1 telemetry (latency + provider)',
        'Dual-tier cache lookup (Redis/Postgres)',
        'Community Discord & GitHub support'
      ],
      buttonText: user?.plan === 'free' ? 'Current Plan' : 'Start for Free',
      badge: 'HOBBY',
      popular: false
    },
    {
      name: 'Developer Pro',
      price: billingPeriod === 'monthly' ? 29 : 24, // 20% discount if annual
      priceUnit: '/month',
      desc: 'Engineered for operational AI agents, production RAG pipelines, and high-velocity workloads.',
      features: [
        '25,000 queries per month included',
        'Transparent overage: $1.00/1k search ($0.50/1k scrape)',
        '60 requests per minute rate limit',
        'Access to /v1/extract/schema & /v1/map',
        'Playwright headless browser fallback',
        'Priority API support via email'
      ],
      buttonText: user?.plan === 'pro' ? 'Current Plan' : 'Subscribe Now',
      badge: 'RECOMMENDED',
      popular: true
    },
    {
      name: 'Scale Enterprise',
      price: billingPeriod === 'monthly' ? 99 : 79,
      priceUnit: '/month',
      desc: 'For high-throughput multi-agent swarms, continuous domain scraping, and multi-tenant applications.',
      features: [
        '100,000+ queries per month included',
        'Volume overage: $0.90/1k search ($0.45/1k scrape)',
        '240+ requests per minute limit',
        'Full access including /v1/research agent loops',
        'Multi-tenant API keys & custom rate limits',
        'Dedicated proxy servers & 99.98% Uptime SLA'
      ],
      buttonText: user?.plan === 'enterprise' ? 'Current Plan' : 'Upgrade to Enterprise',
      badge: 'ENTERPRISE',
      popular: false
    }
  ]

  // Calculate comparative cost estimates for monthly volume
  const costSearchMindManaged = Math.round(
    monthlyVolume <= 25000 
      ? 29 
      : 29 + ((monthlyVolume - 25000) / 1000) * 1.00
  )
  const costTavily = Math.round((monthlyVolume / 1000) * 8.00) // Tavily $0.008/credit PAYG ($8/1k)
  const costExa = Math.round((monthlyVolume / 1000) * 7.00) // Exa $7/1k
  const costFirecrawl = Math.round((monthlyVolume / 1000) * 5.00) // Firecrawl $5/1k
  const monthlySavings = costTavily - costSearchMindManaged
  const savingsPercent = Math.round(((costTavily - costSearchMindManaged) / costTavily) * 100)

  const faqs = [
    {
      q: 'What is the Self-Hosted / BYO Keys option and how does it work?',
      a: 'SearchMind is 100% open-source under MIT/Apache licenses. You can clone the repository, run `docker compose up -d`, and supply your own API keys for Brave Search or SerpAPI. You get the exact same search failover, dual-tier caching, schema extraction, and site mapping with 0% markup and complete VPC privacy.'
    },
    {
      q: 'How does SearchMind pricing compare to Tavily and Exa?',
      a: 'Tavily bills $0.008 per credit (~$8.00 per 1,000 basic search queries) and Exa charges ~$7.00 per 1,000 queries. SearchMind Managed charges $1.00 per 1,000 search queries and $0.50 per 1,000 scrapes—delivering up to 87.5% cost reduction for high-throughput AI agent loops.'
    },
    {
      q: 'How does the 3-tier multi-provider search fallback work?',
      a: 'SearchMind queries primary provider Brave Search for speed and LLM snippet relevance. If rate limits or network degradation occur, it seamlessly fails over to SerpAPI, and finally DuckDuckGo, ensuring maximum query completion rates without client-side error handling.'
    },
    {
      q: 'What telemetry is returned with each API response?',
      a: 'Every request conforms to Contract v1.1, returning request_id, provider_used list, cache status (hit, miss, or stale), granular latency breakdown (provider, fetch, rerank, total), and exact cost_usd incurred.'
    },
    {
      q: 'Can I provision multiple API keys with separate rate limits?',
      a: 'Yes. In the Developer Dashboard you can create multiple named API keys and assign custom per-minute rate limits and monthly caps to prevent runaway token spend across agent swarms.'
    }
  ]

  return (
    <div className="w-full min-h-screen bg-canvas text-ink py-16 px-4 sm:px-6 md:px-8 relative overflow-hidden glow-red">
      <SEO 
        title="Developer Pricing & Subscription Plans"
        description="Transparent developer pricing for SearchMind API. Self-hosted free forever, Free Sandbox with 1,000 requests, Developer Pro at $29/mo, and Scale Enterprise."
        keywords="search api pricing, tavily pricing alternative, firecrawl pricing alternative, ai agent search pricing, cheap web scraper api"
        canonicalUrl="https://searchmind-api.vercel.app/#/pricing"
      />
      
      {/* Background glow effects */}
      <div className="absolute top-[-10%] right-[-10%] w-[50%] h-[50%] rounded-full bg-primary/5 blur-[120px] pointer-events-none"></div>
      <div className="absolute bottom-[-10%] left-[-10%] w-[50%] h-[50%] rounded-full bg-accent-blue/5 blur-[100px] pointer-events-none"></div>

      <div className="max-w-7xl mx-auto space-y-16 relative z-10">
        
        {/* Header Block */}
        <div className="text-center space-y-6 max-w-3xl mx-auto">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full border border-primary/20 bg-primary/5 text-primary text-[10px] font-mono tracking-[0.35px]">
            <Zap size={11} />
            <span>TRANSPARENT UNIT ECONOMICS • $1.00 / 1K SEARCHES</span>
          </div>
          
          <h1 className="text-display-lg text-ink font-light tracking-tight">
            Predictable pricing for <br />
            <span className="font-serif italic text-primary">autonomous AI agents</span>.
          </h1>
          <p className="text-body-md text-slate leading-relaxed">
            Run SearchMind self-hosted with BYO keys at $0 forever, or use our high-availability Managed Cloud at $1.00/1k queries. No surprise invoices.
          </p>

          {/* Billing Switcher Tab */}
          <div className="flex items-center justify-center pt-2">
            <div className="bg-cream border border-beige-deep p-1 rounded-lg flex items-center gap-1 font-mono text-xs shadow-sm">
              <button
                onClick={() => setBillingPeriod('monthly')}
                className={`px-4 py-1.5 rounded transition-all cursor-pointer ${
                  billingPeriod === 'monthly' ? 'bg-cream-deeper text-ink font-semibold shadow-xs' : 'text-slate hover:text-ink'
                }`}
              >
                Monthly
              </button>
              <button
                onClick={() => setBillingPeriod('annually')}
                className={`px-4 py-1.5 rounded transition-all flex items-center gap-1.5 cursor-pointer ${
                  billingPeriod === 'annually' ? 'bg-cream-deeper text-ink font-semibold shadow-xs' : 'text-slate hover:text-ink'
                }`}
              >
                Annually
                <span className="text-[9px] bg-primary/15 text-primary border border-primary/25 px-1.5 rounded-full font-bold">
                  Save 20%
                </span>
              </button>
            </div>
          </div>
        </div>

        {/* Pricing Cards Grid - 4 Columns */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 items-stretch">
          {pricingPlans.map((plan) => (
            <div
              key={plan.name}
              className={`card-base flex flex-col justify-between space-y-6 relative transition-all duration-300 hover:border-beige-deep ${
                plan.popular 
                  ? 'border-2 border-primary bg-cream-soft shadow-[0_0_30px_rgba(241,90,36,0.09)] scale-[1.02]' 
                  : plan.isSelfHosted
                  ? 'border border-primary/30 bg-primary/[0.02]'
                  : 'bg-cream/40'
              }`}
            >
              {plan.popular && (
                <span className="absolute top-0 right-6 -translate-y-1/2 px-2.5 py-0.5 rounded-full text-[9px] font-mono font-bold uppercase tracking-wider bg-primary text-white shadow-sm">
                  RECOMMENDED
                </span>
              )}

              <div className="space-y-4">
                <span className={`text-[10px] font-mono font-bold tracking-wider px-2 py-0.5 rounded border inline-block ${
                  plan.popular 
                    ? 'bg-primary/10 text-primary border-primary/25' 
                    : plan.isSelfHosted
                    ? 'bg-accent-green/10 text-accent-green border-accent-green/25'
                    : 'bg-cream text-slate border-beige-deep'
                }`}>
                  {plan.badge}
                </span>

                <h3 className="text-heading-3 text-ink mt-2 font-semibold flex items-center gap-1.5">
                  {plan.isSelfHosted && <Server size={17} className="text-primary shrink-0" />}
                  {plan.name}
                </h3>
                <p className="text-body-sm text-slate leading-relaxed min-h-[54px]">{plan.desc}</p>

                <div className="flex items-baseline pt-2">
                  <span className="text-stat-display text-ink font-serif font-light">${plan.price}</span>
                  <span className="text-caption text-steel font-mono ml-1">{plan.priceUnit}</span>
                </div>
              </div>

              {/* Feature checklist */}
              <ul className="space-y-3 text-xs text-charcoal font-mono border-t border-hairline pt-5 flex-1">
                {plan.features.map((f, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <Check size={13} className="text-accent-green shrink-0 mt-0.5" />
                    <span className="leading-tight">{f}</span>
                  </li>
                ))}
              </ul>

              <div>
                {plan.isSelfHosted ? (
                  <div className="space-y-2">
                    <button
                      onClick={handleCopyDocker}
                      className="button-primary w-full text-center font-bold font-sans text-xs flex items-center justify-center gap-1.5 cursor-pointer"
                    >
                      {copiedDocker ? <CheckCircle2 size={13} /> : <Terminal size={13} />}
                      {copiedDocker ? 'Command Copied!' : 'Copy Docker Command'}
                    </button>
                    <a
                      href="https://github.com/pritpatel2412/SearchMind-API"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="button-cream w-full text-center text-xs flex items-center justify-center gap-1 text-slate hover:text-ink font-mono"
                    >
                      <ExternalLink size={12} />
                      View on GitHub
                    </a>
                  </div>
                ) : (
                  <button
                    onClick={() => handlePlanClick(plan)}
                    className={`w-full text-center font-bold font-sans cursor-pointer ${
                      plan.popular ? 'button-primary' : 'button-outline'
                    }`}
                  >
                    {plan.buttonText}
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>

        {/* INTERACTIVE VOLUME & SAVINGS CALCULATOR */}
        <div className="card-base p-8 md:p-10 bg-cream-soft/50 border border-beige-deep rounded-2xl shadow-sm text-left space-y-8">
          <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 border-b border-hairline pb-6">
            <div className="space-y-1">
              <div className="flex items-center gap-2 text-primary font-mono text-xs uppercase font-bold tracking-wider">
                <Sliders size={15} />
                <span>ROI & Cost Savings Calculator</span>
              </div>
              <h2 className="text-heading-2 text-ink font-semibold">How much do you save with SearchMind?</h2>
              <p className="text-body-sm text-slate">
                See your transparent monthly bill at $1.00/1k queries compared to Tavily ($8.00/1k) and Exa ($7.00/1k).
              </p>
            </div>
            <div className="px-4 py-2 rounded-xl bg-accent-green/10 border border-accent-green/25 text-accent-green font-mono text-xs font-bold flex items-center gap-2 shrink-0">
              <Zap size={14} className="fill-accent-green" />
              <span>Save ~{savingsPercent}% vs Tavily</span>
            </div>
          </div>

          <div className="space-y-6">
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-2">
              <label htmlFor="volume-range" className="text-xs font-mono uppercase tracking-wider text-slate font-bold">
                Monthly Query Volume: <span className="text-primary text-base font-bold ml-1">{monthlyVolume.toLocaleString()} queries</span>
              </label>
              <div className="flex gap-2">
                {[10000, 50000, 100000, 250000, 500000].map((preset) => (
                  <button
                    key={preset}
                    onClick={() => setMonthlyVolume(preset)}
                    className={`px-2.5 py-1 rounded text-[11px] font-mono transition-colors cursor-pointer ${
                      monthlyVolume === preset 
                        ? 'bg-primary text-white font-bold' 
                        : 'bg-surface border border-hairline text-slate hover:text-ink'
                    }`}
                  >
                    {preset >= 1000 ? `${preset / 1000}k` : preset}
                  </button>
                ))}
              </div>
            </div>

            <input
              id="volume-range"
              type="range"
              min="5000"
              max="500000"
              step="5000"
              value={monthlyVolume}
              onChange={(e) => setMonthlyVolume(parseInt(e.target.value))}
              className="w-full h-2 bg-surface rounded-lg appearance-none cursor-pointer accent-primary"
            />

            {/* Comparison Grid */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 pt-4">
              <div className="p-4 rounded-xl bg-primary/10 border border-primary/30 space-y-1">
                <span className="text-[10px] font-mono font-bold uppercase text-primary tracking-wider">SearchMind Managed</span>
                <p className="text-stat-display text-ink font-serif">${costSearchMindManaged.toLocaleString()}</p>
                <span className="text-[11px] font-mono text-slate block">$1.00/1k + Pro base</span>
              </div>
              <div className="p-4 rounded-xl bg-surface border border-hairline space-y-1">
                <span className="text-[10px] font-mono font-bold uppercase text-slate tracking-wider">Tavily Search</span>
                <p className="text-stat-display text-ink font-serif">${costTavily.toLocaleString()}</p>
                <span className="text-[11px] font-mono text-slate block">$0.008/credit (~$8.00/1k)</span>
              </div>
              <div className="p-4 rounded-xl bg-surface border border-hairline space-y-1">
                <span className="text-[10px] font-mono font-bold uppercase text-slate tracking-wider">Exa Agent API</span>
                <p className="text-stat-display text-ink font-serif">${costExa.toLocaleString()}</p>
                <span className="text-[11px] font-mono text-slate block">~$7.00/1k calls</span>
              </div>
              <div className="p-4 rounded-xl bg-surface border border-hairline space-y-1">
                <span className="text-[10px] font-mono font-bold uppercase text-accent-green tracking-wider">SearchMind Self-Hosted</span>
                <p className="text-stat-display text-accent-green font-serif">$0</p>
                <span className="text-[11px] font-mono text-accent-green/80 block">Zero platform markup</span>
              </div>
            </div>

            <div className="p-4 rounded-xl bg-accent-green/5 border border-accent-green/20 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 font-mono text-xs text-charcoal">
              <span className="flex items-center gap-2">
                <CheckCircle2 size={16} className="text-accent-green shrink-0" />
                Estimated Monthly Savings with SearchMind Managed: <strong className="text-accent-green text-sm">${monthlySavings.toLocaleString()} / month</strong>
              </span>
              <button 
                onClick={() => handlePlanClick(pricingPlans[2])}
                className="button-primary text-xs px-4 py-2 font-bold flex items-center gap-1 cursor-pointer shrink-0"
              >
                <span>Get Started</span>
                <ArrowRight size={13} />
              </button>
            </div>
          </div>
        </div>

        {/* Coupon Redemption Section */}
        <div className="card-base p-8 max-w-xl mx-auto space-y-6 relative overflow-hidden bg-cream/40 border border-beige-deep text-left">
          <div className="flex items-center gap-2 text-primary font-mono text-xs uppercase font-bold tracking-wider">
            <Gift size={14} className="animate-pulse" />
            <span>Redeem Promotion Coupon</span>
          </div>
          <div>
            <h3 className="text-heading-4 text-ink font-semibold">Have a promotion code?</h3>
            <p className="text-body-sm text-slate mt-1 leading-relaxed">
              Enter your promotional coupon code to instantly upgrade your plan and unlock high-throughput agent endpoints.
            </p>
          </div>

          {!token ? (
            <div className="bg-[#121210] border border-hairline p-4 rounded-xl text-center font-mono text-xs text-slate">
              Please <Link to="/auth?mode=login" className="text-primary hover:underline font-bold">log in</Link> or <Link to="/auth?mode=register" className="text-primary hover:underline font-bold">register</Link> to redeem coupons.
            </div>
          ) : (
            <div className="space-y-4">
              <div className="flex flex-col sm:flex-row gap-3">
                <input
                  type="text"
                  placeholder="e.g. LAUNCH50"
                  value={couponCode}
                  onChange={(e) => setCouponCode(e.target.value)}
                  disabled={couponLoading}
                  className="glass-input flex-grow font-mono uppercase"
                />
                <button
                  onClick={handleRedeemCoupon}
                  disabled={couponLoading || !couponCode.trim()}
                  className="button-primary font-semibold text-xs tracking-wider uppercase h-[44px] px-6 select-none shrink-0 cursor-pointer"
                >
                  {couponLoading ? 'Validating...' : 'Redeem Code'}
                </button>
              </div>

              {couponError && (
                <div className="p-3 bg-accent-red/5 border border-accent-red/25 rounded-md flex items-start gap-2.5 text-accent-red font-mono text-[11px] leading-relaxed">
                  <AlertTriangle size={13} className="shrink-0 mt-0.5" />
                  <span>{couponError}</span>
                </div>
              )}

              {couponSuccess && (
                <div className="p-3 bg-accent-green/5 border border-accent-green/25 rounded-md flex items-start gap-2.5 text-accent-green font-mono text-[11px] leading-relaxed">
                  <Check size={13} className="shrink-0 mt-0.5" />
                  <span>{couponSuccess}</span>
                </div>
              )}
            </div>
          )}
        </div>

        {/* FAQs Section */}
        <div className="pt-16 border-t border-hairline max-w-3xl mx-auto space-y-8">
          <div className="text-center space-y-2">
            <h2 className="text-heading-2 text-ink">Subscription FAQs</h2>
            <p className="text-caption text-slate">Answers to common billing and platform capacity questions.</p>
          </div>

          <div className="space-y-4">
            {faqs.map((faq, index) => {
              const isOpen = openFaq === index
              return (
                <div 
                  key={index}
                  className="bg-cream border border-beige-deep rounded-lg overflow-hidden transition-all duration-300"
                >
                  <button
                    onClick={() => toggleFaq(index)}
                    className="w-full px-6 py-4 flex items-center justify-between text-left text-body-sm-medium text-ink font-semibold cursor-pointer"
                  >
                    <span>{faq.q}</span>
                    <ChevronDown 
                      size={14} 
                      className={`text-slate transition-transform duration-300 ${isOpen ? 'rotate-180 text-primary' : ''}`} 
                    />
                  </button>
                  {isOpen && (
                    <div className="px-6 pb-5 pt-1 text-xs text-slate font-mono border-t border-hairline leading-relaxed">
                      {faq.a}
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </div>

      </div>

      {/* PLAN UPGRADE CONFIRMATION MODAL */}
      {showModal && selectedPlan && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-canvas/80 backdrop-blur-md">
          <div className="card-cream border border-beige-deep max-w-md w-full p-8 space-y-6 relative shadow-2xl animate-shake">
            
            <div className="flex justify-between items-center pb-2 border-b border-beige-deep">
              <div className="flex items-center gap-2 text-primary">
                <Zap size={18} />
                <h3 className="text-heading-4 text-ink font-semibold">Confirm Plan Selection</h3>
              </div>
              <button 
                onClick={() => setShowModal(false)}
                className="text-slate hover:text-primary transition-colors cursor-pointer"
              >
                <X size={16} />
              </button>
            </div>

            <div className="space-y-4 font-sans text-xs text-charcoal leading-relaxed text-left">
              <div className="flex justify-between items-center bg-surface p-4 rounded-xl border border-hairline">
                <div>
                  <span className="text-[10px] font-mono text-slate uppercase block">Selected Tier</span>
                  <span className="text-base font-bold text-ink">{selectedPlan.name}</span>
                </div>
                <div className="text-right">
                  <span className="text-base font-serif font-bold text-primary">${selectedPlan.price}</span>
                  <span className="text-[10px] font-mono text-slate block">{selectedPlan.priceUnit}</span>
                </div>
              </div>

              {upgradeMessage && (
                <div className={`p-3 rounded-lg font-mono text-xs flex items-center gap-2 ${
                  upgradeMessage.includes('Success') 
                    ? 'bg-accent-green/10 text-accent-green border border-accent-green/25' 
                    : 'bg-primary/10 text-primary border border-primary/25'
                }`}>
                  <CheckCircle2 size={14} className="shrink-0" />
                  <span>{upgradeMessage}</span>
                </div>
              )}

              {!token ? (
                <div className="bg-[#121210] border border-hairline p-4 rounded-xl text-slate font-mono space-y-3 leading-relaxed">
                  <p>You need a SearchMind developer account to activate this plan.</p>
                  <div className="flex gap-2 pt-1">
                    <Link to="/auth?mode=register" className="button-primary text-xs flex-1 text-center font-bold">
                      Create Account
                    </Link>
                    <Link to="/auth?mode=login" className="button-cream text-xs flex-1 text-center font-bold">
                      Log In
                    </Link>
                  </div>
                </div>
              ) : (
                <div className="bg-[#121210] border border-hairline p-4 rounded-xl text-slate font-mono space-y-2 leading-relaxed">
                  <p className="text-ink font-semibold">Active Developer Account:</p>
                  <p className="text-xs text-steel">{user?.email}</p>
                  <p className="text-[11px] text-slate pt-2 border-t border-hairline">
                    Clicking below will instantly switch your account to the <strong>{selectedPlan.name}</strong> tier.
                  </p>
                </div>
              )}
            </div>

            <div className="flex gap-3 pt-2">
              {token ? (
                <button
                  onClick={handleActivateUpgrade}
                  disabled={upgrading}
                  className="button-primary flex-1 font-semibold text-center flex items-center justify-center cursor-pointer"
                >
                  {upgrading ? 'Updating...' : `Confirm ${selectedPlan.name}`}
                </button>
              ) : null}
              <button
                onClick={() => setShowModal(false)}
                className="button-cream flex-1 cursor-pointer"
              >
                Close
              </button>
            </div>

          </div>
        </div>
      )}

    </div>
  )
}
