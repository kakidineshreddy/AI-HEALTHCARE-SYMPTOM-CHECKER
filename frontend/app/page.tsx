import Link from "next/link";
import { ArrowRight, HeartPulse, ShieldAlert } from "lucide-react";
import { SpaceBackground } from "@/components/SpaceBackground";

export default function HomePage() {
  return (
    <main className="page">
      <SpaceBackground />
      <section className="content hero">
        <div className="hero-copy">
          <div className="eyebrow">Full-stack AI systems</div>
          <h1>AI Safety Projects</h1>
          <p>
            Two production-minded applications: a responsible symptom checker that explains possible conditions without diagnosing,
            and a real-time fraud dashboard with streaming anomaly detection.
          </p>
          <div className="hero-actions">
            <Link className="button primary" href="/healthcare">
              Healthcare Checker <ArrowRight size={18} />
            </Link>
            <Link className="button" href="/fraud">
              Fraud Dashboard <ArrowRight size={18} />
            </Link>
          </div>
        </div>
      </section>
      <section className="content section grid">
        <Link className="card project-card" href="/healthcare">
          <HeartPulse size={28} />
          <h2>AI Healthcare Symptom Checker</h2>
          <p>Top condition candidates, confidence bars, explanations, follow-up questions, and clinician guidance with clear disclaimers.</p>
        </Link>
        <Link className="card project-card" href="/fraud">
          <ShieldAlert size={28} />
          <h2>Fraud Detection Dashboard</h2>
          <p>Live transaction replay, risk scoring, WebSocket alerts, filters, analytics, and model-vote transparency.</p>
        </Link>
      </section>
    </main>
  );
}

