"use client";

import type { ButtonHTMLAttributes, ReactNode } from "react";
import { Loader2 } from "lucide-react";

export function LoadingButton({
  loading,
  children,
  className = "",
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { loading?: boolean; children: ReactNode }) {
  return (
    <button className={`button ${className}`} disabled={loading || props.disabled} {...props}>
      {loading ? <Loader2 size={18} className="spin" /> : null}
      {children}
    </button>
  );
}
