import Link from "next/link";

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="flex min-h-screen bg-[#101626] text-slate-200 font-sans">
      {/* Sidebar */}
      <aside className="w-64 border-r border-[#c9a46a]/20 bg-[#1a2340] flex flex-col relative z-20 shadow-2xl">
        <div className="p-8 border-b border-[#c9a46a]/20">
          <h1 className="text-2xl font-bold tracking-wider text-[#c9a46a]" style={{ fontFamily: 'Montserrat, sans-serif' }}>TRITON</h1>
          <p className="text-sm font-medium text-white tracking-widest uppercase mt-1 opacity-80" style={{ fontFamily: 'Montserrat, sans-serif' }}>Capital Inc.</p>
          <div className="h-0.5 w-12 bg-[#c9a46a] mt-4 rounded-full"></div>
        </div>

        <nav className="flex-1 p-6 space-y-3">
          <Link
            href="/dashboard"
            className="flex items-center gap-4 px-4 py-3.5 rounded-xl text-sm font-bold text-slate-300 bg-white/5 border border-white/5 hover:bg-[#c9a46a]/15 hover:text-[#e2c792] hover:border-[#c9a46a]/30 transition-all duration-300 shadow-sm"
          >
            <span className="text-xl">✨</span>
            New Content Batch
          </Link>
          <Link
            href="/dashboard/sources"
            className="flex items-center gap-4 px-4 py-3.5 rounded-xl text-sm font-bold text-slate-300 bg-white/5 border border-white/5 hover:bg-[#c9a46a]/15 hover:text-[#e2c792] hover:border-[#c9a46a]/30 transition-all duration-300 shadow-sm"
          >
            <span className="text-xl">📂</span>
            Source Library
          </Link>
        </nav>

        <div className="p-6 border-t border-[#c9a46a]/20 bg-black/30 backdrop-blur-md">
          <p className="text-xs text-slate-500 font-semibold tracking-wider uppercase text-center">© 2026 Triton Capital Inc.</p>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 bg-[#101626] text-slate-200 overflow-y-auto relative">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-[#1a2340] via-[#101626] to-[#101626] pointer-events-none"></div>
        <div className="relative z-10">
          {children}
        </div>
      </main>
    </div>
  );
}