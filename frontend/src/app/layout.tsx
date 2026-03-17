import "./globals.css";
import { ReactNode } from "react";

export const metadata = {
  title: "Intel Partner Experience Intelligence Hub",
  description: "Competitive intelligence and partner experience dashboard"
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
