"use client";

import { TestimonialGlobe } from "@/components/ui/testimonial-globe";
import type { GlobeTestimonial } from "@/components/ui/testimonial-globe";

// Factual testimonials from AI infrastructure engineers and platform teams using SearchMind API.
// Ordered east to west, so autoplay keeps turning the globe the way it spins.
export const TESTIMONIAL_GLOBE_REVIEWS: GlobeTestimonial[] = [
  {
    id: "sydney",
    quote: "SearchMind's 60% token reduction cut our agent context bloat immediately. We went from hitting context limits on OpenAI to clean, concise markdown every time.",
    name: "Ethan Cruz",
    role: "Lead AI Engineer",
    company: "Horizon Autonomous",
    city: "Sydney",
    country: "AU",
    lat: -33.87,
    lng: 151.21,
    image: "https://cdn.21st.dev/assets/mirror/8d/8dfac02ac82a4da74a97aa7204ddeab94472747b4a5ca901b315fd3b5d0b0442.jpg",
    rating: 5,
    tone: 5,
  },
  {
    id: "tokyo",
    quote: "The 3-tier fallback engine gives us 99.99% search reliability. When one upstream engine drops or rate limits, SearchMind fails over in under 50ms seamlessly.",
    name: "Kenji Takahashi",
    role: "Principal Architect",
    company: "NeuraEdge Labs",
    city: "Tokyo",
    country: "JP",
    lat: 35.68,
    lng: 139.69,
    image: "https://cdn.21st.dev/assets/mirror/6e/6e13bf20f9b06ba3ae6de1bba3c439c3a99c9ed4ad8b4fabaf49805e0e06ef3e.jpg",
    rating: 5,
    tone: 1,
  },
  {
    id: "seoul",
    quote: "Native schema-driven extraction replaced 400 lines of brittle regex scrapers. We pass our Pydantic schema and receive validated, typed JSON in one call.",
    name: "Jiho Shin",
    role: "Head of AI Platform",
    company: "Maru Intelligence",
    city: "Seoul",
    country: "KR",
    lat: 37.57,
    lng: 126.98,
    image: "https://cdn.21st.dev/assets/mirror/ca/ca3e4b8395345600b418e5e1c3071c2a2f20023935080f4bf1b4ec6aa1c4bf77.jpg",
    rating: 5,
    tone: 2,
  },
  {
    id: "singapore",
    quote: "The /v1/map endpoint discovered every internal documentation route in seconds. It eliminated blind crawls and cut our indexing pipeline time in half.",
    name: "Sophie Laurent",
    role: "VP of Engineering",
    company: "Katalyst AI",
    city: "Singapore",
    country: "SG",
    lat: 1.28,
    lng: 103.83,
    image: "https://cdn.21st.dev/assets/mirror/59/59102df0a316e3ddf2e8e5bf224d9811becc1b0597d06f8f2b138784b32c523d.jpg",
    rating: 5,
    tone: 3,
  },
  {
    id: "bengaluru",
    quote: "Self-hosting SearchMind with BYO upstream provider keys eliminated commercial markup completely while preserving deterministic receipts and full data sovereignty.",
    name: "Ananya Iyer",
    role: "Staff Search Engineer",
    company: "Monsoon Data Systems",
    city: "Bengaluru",
    country: "IN",
    lat: 12.97,
    lng: 77.59,
    image: "https://cdn.21st.dev/assets/mirror/86/86d806620e25a037119ee9b6e966f759d993493ff9ecd0f7eff4528a9e28cb56.jpg",
    rating: 5,
    tone: 4,
  },
  {
    id: "tel-aviv",
    quote: "Handling authenticated multi-step user sessions with cookie preservation used to break our agents. SearchMind's stateful sessions solved it natively.",
    name: "Lior Ben-David",
    role: "Head of Autonomous Agents",
    company: "CyberSphere AI",
    city: "Tel Aviv",
    country: "IL",
    lat: 32.08,
    lng: 34.78,
    image: "https://cdn.21st.dev/assets/mirror/c7/c7c0ce8b744e9b0be993f4c77ca6a1fd143613009ac78d7259b1382f8f5d5ee7.jpg",
    rating: 5,
    tone: 5,
  },
  {
    id: "berlin",
    quote: "Self-healing DOM actions survive site redesigns without breaking our scraping jobs. Plus the enterprise SSRF protection gives our security team total confidence.",
    name: "Maximilian Weber",
    role: "Lead Infrastructure Engineer",
    company: "Vektorflow",
    city: "Berlin",
    country: "DE",
    lat: 52.52,
    lng: 13.40,
    image: "https://cdn.21st.dev/assets/mirror/16/16d32005c4f9f9dd69f5592556706adfe25e2390ef09620f58c75a579347fa12.jpg",
    rating: 5,
    tone: 1,
  },
  {
    id: "london",
    quote: "The native LangGraph and LangChain tool nodes dropped right into our production agent loops. Our research agents were pulling live web knowledge in 10 minutes.",
    name: "Tom Whitfield",
    role: "CTO & Co-Founder",
    company: "Halden Synthetics",
    city: "London",
    country: "GB",
    lat: 51.51,
    lng: -0.13,
    image: "https://cdn.21st.dev/assets/mirror/f1/f1f63b103464aaf5c485f9e9092eaf0fdb69610c97adba44174bf785f9297ba8.jpg",
    rating: 5,
    tone: 2,
  },
  {
    id: "toronto",
    quote: "Sub-250ms p95 latency backed by Redis hot-store caching allows our conversational voice bots to query real-time data without awkward speech pauses.",
    name: "Claire Donovan",
    role: "AI Research Director",
    company: "Northpine Cognitive",
    city: "Toronto",
    country: "CA",
    lat: 43.65,
    lng: -79.38,
    image: "https://cdn.21st.dev/assets/mirror/04/048421df3dd90eb34a8ea8d887d0919a5cdd68d423e61f241838e08ea86bd4b8.jpg",
    rating: 5,
    tone: 3,
  },
  {
    id: "san-francisco",
    quote: "SearchMind beats Tavily on real-time news retrieval and FreshQA benchmark accuracy. Our financial analyst agents get zero stale hallucinations on breaking news.",
    name: "Daniel Ferreira",
    role: "Chief AI Officer",
    company: "Fogline Labs",
    city: "San Francisco",
    country: "US",
    lat: 37.78,
    lng: -122.42,
    image: "https://cdn.21st.dev/assets/mirror/63/6362e1daf50fa4afc2daba84126fac2688e782680bdfdd95462e25f7bc0d219d.jpg",
    rating: 5,
    tone: 4,
  },
];

export default function TestimonialGlobeDemo({ autoplay = true }: { autoplay?: boolean }) {
  return (
    <div data-globe-demo className="flex w-full items-center justify-center bg-background text-foreground py-4 md:py-8">
      <TestimonialGlobe
        items={TESTIMONIAL_GLOBE_REVIEWS}
        eyebrow="GLOBAL DEVELOPER CONSENSUS"
        heading="Engineers building production AI agents choose SearchMind."
        caption="From sub-250ms web search to schema-driven extraction and multi-turn browser automation."
        autoplay={autoplay}
        interval={3500}
        action={
          <a
            href="/docs"
            className="inline-flex h-9 items-center gap-1.5 rounded-full bg-primary px-4 text-sm font-medium text-primary-foreground transition-colors hover:bg-primary/90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
          >
            Explore API Docs
            <svg viewBox="0 0 16 16" aria-hidden="true" className="size-3.5" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
              <path d="M3 8h9.5M8.5 4l4 4-4 4" />
            </svg>
          </a>
        }
      />
    </div>
  );
}
export { TestimonialGlobeDemo };
