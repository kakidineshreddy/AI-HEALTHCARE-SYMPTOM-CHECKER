"use client";

import Link from "next/link";
import { Activity, HeartPulse, ShieldAlert } from "lucide-react";

export function SiteNav() {
  return (
    <nav className="nav">
      <Link className="nav-logo" href="/">
        <Activity size={20} />
        AI Safety Projects
      </Link>
      <div className="nav-links">
        <Link className="nav-link" href="/healthcare">
          <HeartPulse size={16} /> Healthcare
        </Link>
        <Link className="nav-link" href="/fraud">
          <ShieldAlert size={16} /> Fraud
        </Link>
        <Link className="nav-link" href="/about">
          About
        </Link>
      </div>
    </nav>
  );
}

