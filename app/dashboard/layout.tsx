import Link from "next/link";

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="flex min-h-screen bg-white text-black">
      {/* Sidebar */}
      <aside className="w-64 border-r border-gray-200 bg-white flex flex-col">
        <div className="p-6 border-b border-gray-200">
          <h1 className="text-lg font-bold text-black">Triton Capital</h1>
          <p className="text-xs text-gray-500 mt-1">Content Automation</p>
        </div>

        <nav className="flex-1 p-4 space-y-1">
          <Link
            href="/dashboard/new"
            className="flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-100 transition"
          >
            <span>➕</span>
            Add New Source
          </Link>
          <Link
            href="/dashboard/sources"
            className="flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-100 transition"
          >
            <span>📂</span>
            Source Library
          </Link>
        </nav>

        <div className="p-4 border-t border-gray-200">
          <p className="text-xs text-gray-400">Triton Capital © 2026</p>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 bg-white text-black overflow-y-auto">
        {children}
      </main>
    </div>
  );
}