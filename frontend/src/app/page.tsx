import Link from "next/link";

export default function HomePage() {
  return (
    <main className="container">
      <h1>Intel Partner Experience Intelligence Hub</h1>
      <p>Unified competitive intelligence, journey friction mapping, persona simulation, and change radar.</p>
      <Link href="/overview">Go to Dashboard</Link>
    </main>
  );
}
