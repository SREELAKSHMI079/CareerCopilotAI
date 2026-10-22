import {
  LayoutDashboard,
  FileText,
  BriefcaseBusiness,
  MessageSquare,
  Settings,
} from "lucide-react";

function Sidebar() {
  return (
    <aside className="hidden w-64 flex-col border-r border-slate-200 bg-white md:flex">

      <div className="flex flex-1 flex-col px-4 py-6">

        <nav className="space-y-2">

          <a
            href="#"
            className="flex items-center gap-3 rounded-xl bg-indigo-50 px-4 py-3 text-sm font-semibold text-indigo-700"
          >
            <LayoutDashboard size={19} />
            Dashboard
          </a>

          <a
            href="#"
            className="flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium text-slate-600 transition hover:bg-slate-50 hover:text-slate-900"
          >
            <FileText size={19} />
            Resume Analysis
          </a>

          <a
            href="#"
            className="flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium text-slate-600 transition hover:bg-slate-50 hover:text-slate-900"
          >
            <BriefcaseBusiness size={19} />
            Job Matching
          </a>

          <a
            href="#"
            className="flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium text-slate-600 transition hover:bg-slate-50 hover:text-slate-900"
          >
            <MessageSquare size={19} />
            Interview Coach
          </a>

        </nav>

        <div className="mt-auto border-t border-slate-200 pt-4">

          <a
            href="#"
            className="flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium text-slate-600 transition hover:bg-slate-50 hover:text-slate-900"
          >
            <Settings size={19} />
            Settings
          </a>

        </div>

      </div>

    </aside>
  );
}

export default Sidebar;