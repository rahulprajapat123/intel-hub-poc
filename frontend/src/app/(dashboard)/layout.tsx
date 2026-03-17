import { ReactNode } from "react";
import { DashboardNav } from "@/components/dashboard-nav";

export default function DashboardLayout({ children }: { children: ReactNode }) {
  return (
    <main className="container">
      <h1>Intel Partner Experience Intelligence Hub</h1>
      <DashboardNav />
      {children}
    </main>
  );
}
