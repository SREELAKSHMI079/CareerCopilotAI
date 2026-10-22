import { Bell, Sparkles } from "lucide-react";

function Navbar() {
  return (
    <header className="flex h-16 items-center justify-between border-b border-slate-200 bg-white px-6">
      
      <div className="flex items-center gap-2">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-indigo-600">
          <Sparkles size={18} className="text-white" />
        </div>

        <span className="text-lg font-bold tracking-tight text-slate-900">
          Career<span className="text-indigo-600">Copilot</span>
        </span>
      </div>

      <div className="flex items-center gap-4">
        <button className="rounded-lg p-2 text-slate-500 transition hover:bg-slate-100 hover:text-slate-900">
          <Bell size={20} />
        </button>

        <div className="flex h-9 w-9 items-center justify-center rounded-full bg-indigo-100 text-sm font-semibold text-indigo-700">
          SA
        </div>
      </div>

    </header>
  );
}

export default Navbar;