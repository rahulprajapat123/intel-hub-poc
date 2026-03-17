"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const items = [
  ["/overview", "Overview"],
  ["/benchmark", "Benchmark"],
  ["/personas", "Personas"],
  ["/journey", "Journey"],
  ["/radar", "Radar"],
  ["/signals", "Signals"],
  ["/reports", "Reports"],
] as const;

export function DashboardNav() {
  const path = usePathname();
  return (
    <nav className="nav">
      {items.map(([href, label]) => (
        <Link key={href} href={href} className={path === href ? "active" : ""}>
          {label}
        </Link>
      ))}
    </nav>
  );
}
