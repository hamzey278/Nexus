import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";
import { Compass, LayoutDashboard, PlusCircle, FlaskConical, ShieldCheck } from "lucide-react";

export const metadata: Metadata = {
  title: "NEXUS | Agentic Decision-Intelligence Platform",
  description: "See the consequences before they happen. Multi-agent world modeling, simulation, and adversarial decision support.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-slate-950 text-slate-100 flex flex-col antialiased selection:bg-blue-500 selection:text-white">
        {/* Navigation Bar */}
        <header className="sticky top-0 z-50 w-full border-b border-slate-800 bg-slate-950/80 backdrop-blur-md">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
            <div className="flex items-center space-x-6">
              <Link href="/" className="flex items-center space-x-3 group">
                <div className="h-9 w-9 rounded-lg bg-gradient-to-tr from-blue-600 to-cyan-500 flex items-center justify-center text-white shadow-lg shadow-blue-500/20 group-hover:scale-105 transition-transform">
                  <Compass className="h-5 w-5" />
                </div>
                <div>
                  <span className="text-xl font-bold tracking-tight text-white flex items-center gap-1.5">
                    NEXUS
                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-blue-500/10 text-blue-400 border border-blue-500/20 font-medium">
                      v1.0
                    </span>
                  </span>
                  <span className="text-xs text-slate-400 block -mt-1 font-normal">
                    Decision Intelligence
                  </span>
                </div>
              </Link>

              <nav className="hidden md:flex items-center space-x-1 pl-4 border-l border-slate-800">
                <Link
                  href="/dashboard"
                  className="px-3 py-2 rounded-md text-sm font-medium text-slate-300 hover:text-white hover:bg-slate-800/60 transition-colors flex items-center gap-2"
                >
                  <LayoutDashboard className="h-4 w-4 text-slate-400" />
                  Dashboard
                </Link>
                <Link
                  href="/builder"
                  className="px-3 py-2 rounded-md text-sm font-medium text-slate-300 hover:text-white hover:bg-slate-800/60 transition-colors flex items-center gap-2"
                >
                  <PlusCircle className="h-4 w-4 text-slate-400" />
                  New Decision
                </Link>
                <Link
                  href="/evaluation"
                  className="px-3 py-2 rounded-md text-sm font-medium text-slate-300 hover:text-white hover:bg-slate-800/60 transition-colors flex items-center gap-2"
                >
                  <FlaskConical className="h-4 w-4 text-slate-400" />
                  Benchmark Lab
                </Link>
              </nav>
            </div>

            <div className="flex items-center space-x-3">
              <div className="hidden sm:flex items-center gap-2 px-3 py-1 rounded-full bg-slate-900 border border-slate-800 text-xs text-slate-400">
                <ShieldCheck className="h-3.5 w-3.5 text-emerald-400" />
                <span>Deterministic Seed Active</span>
              </div>
              <Link
                href="/builder"
                className="px-4 py-2 text-sm font-medium text-white bg-blue-600 hover:bg-blue-500 rounded-lg shadow-sm transition-colors flex items-center gap-2"
              >
                <PlusCircle className="h-4 w-4" />
                Simulate Decision
              </Link>
            </div>
          </div>
        </header>

        {/* Main Content Area */}
        <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {children}
        </main>

        {/* Footer */}
        <footer className="border-t border-slate-800 bg-slate-950 py-6 text-center text-xs text-slate-500">
          <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-4">
            <p>
              © 2026 NEXUS Decision-Intelligence Platform. Human review remains part of the final decision process.
            </p>
            <div className="flex items-center gap-4 text-slate-400">
              <span>Seed Determinism: Enabled</span>
              <span>•</span>
              <span>Heuristic Verification: Active</span>
            </div>
          </div>
        </footer>
      </body>
    </html>
  );
}
