import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Upload,
  FileText,
  CheckCircle2,
  ArrowRight,
  Sparkles,
  Target,
  BriefcaseBusiness,
  Loader2,
  X,
} from "lucide-react";
import api, { fetchResumes, getErrorMessage } from "../services/api";
import type { Resume } from "../services/api";

interface User {
  full_name: string;
  email: string;
}

function Dashboard() {
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const [user, setUser] = useState<User | null>(null);
  const [resumes, setResumes] = useState<Resume[]>([]);
  const resume = resumes[0];

  const [loadingUser, setLoadingUser] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [dragging, setDragging] = useState(false);

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const getToken = () => {
    return localStorage.getItem("access_token");
  };

  useEffect(() => {
    const fetchUser = async () => {
      const token = getToken();

      if (!token) {
        navigate("/login");
        return;
      }

      try {
        const response = await api.get("/me", {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        setUser(response.data);
        setResumes(await fetchResumes());
      } catch (error) {
        // api.ts already returns the user to sign-in when the session is invalid
        setError(
          getErrorMessage(error, "Unable to load your dashboard.")
        );
      } finally {
        setLoadingUser(false);
      }
    };

    fetchUser();
  }, [navigate]);

  const uploadResume = async (file: File) => {
    setError("");
    setSuccess("");

    if (file.type !== "application/pdf") {
      setError("Please upload a PDF resume.");
      return;
    }

    const token = getToken();

    if (!token) {
      navigate("/login");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setUploading(true);

    try {
      const response = await api.post(
        "/resume/upload",
        formData,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      setResumes((current) => [
        {
          id: response.data.resume_id,
          filename: response.data.filename,
          uploaded_at: new Date().toISOString(),
        },
        ...current,
      ]);

      setSuccess("Resume uploaded successfully.");

    } catch (error) {
      console.error("Resume upload failed:", error);

      setError(
        getErrorMessage(
          error,
          "Unable to upload your resume. Please try again."
        )
      );
    } finally {
      setUploading(false);
    }
  };

  const handleFileSelect = (
    event: React.ChangeEvent<HTMLInputElement>
  ) => {
    const file = event.target.files?.[0];

    if (file) {
      uploadResume(file);
    }

    event.target.value = "";
  };

  const handleDrop = (
    event: React.DragEvent<HTMLDivElement>
  ) => {
    event.preventDefault();

    setDragging(false);

    const file = event.dataTransfer.files?.[0];

    if (file) {
      uploadResume(file);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    navigate("/login");
  };

  if (loadingUser) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <Loader2 className="w-8 h-8 text-indigo-600 animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50">

      {/* Top Navbar */}
      <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-6 lg:px-8">

        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-indigo-600 flex items-center justify-center">
            <Sparkles className="w-5 h-5 text-white" />
          </div>

          <div>
            <h1 className="font-bold text-slate-900">
              Career<span className="text-indigo-600">Copilot</span>
            </h1>

            <p className="text-xs text-slate-400">
              AI Career Intelligence
            </p>
          </div>
        </div>

        <div className="flex items-center gap-4">

          <div className="hidden sm:block text-right">
            <p className="text-sm font-medium text-slate-800">
              {user?.full_name}
            </p>

            <p className="text-xs text-slate-400">
              {user?.email}
            </p>
          </div>

          <div className="w-9 h-9 rounded-full bg-indigo-100 flex items-center justify-center">
            <span className="text-sm font-semibold text-indigo-700">
              {user?.full_name?.charAt(0).toUpperCase()}
            </span>
          </div>

          <button
            onClick={handleLogout}
            className="text-sm text-slate-500 hover:text-slate-900 transition"
          >
            Logout
          </button>

        </div>
      </header>

      {/* Main */}
      <main className="max-w-7xl mx-auto px-6 lg:px-8 py-8">

        {/* Welcome */}
        <div className="mb-8">

          <p className="text-sm font-medium text-indigo-600 mb-2">
            YOUR CAREER WORKSPACE
          </p>

          <h2 className="text-3xl font-bold text-slate-900">
            Good morning, {user?.full_name?.split(" ")[0]} 👋
          </h2>

          <p className="text-slate-500 mt-2">
            Build a stronger profile and discover where your skills can take you.
          </p>

        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-5 mb-8">

          <div className="bg-white border border-slate-200 rounded-2xl p-5">

            <div className="flex items-center justify-between mb-4">

              <div className="w-10 h-10 rounded-xl bg-indigo-50 flex items-center justify-center">
                <FileText className="w-5 h-5 text-indigo-600" />
              </div>

              <span className="text-xs font-medium text-slate-400">
                PROFILE
              </span>

            </div>

            <p className="text-2xl font-bold text-slate-900">
              {resumes.length}
            </p>

            <p className="text-sm text-slate-500 mt-1">
              Resumes uploaded
            </p>

          </div>

          <div className="bg-white border border-slate-200 rounded-2xl p-5">

            <div className="flex items-center justify-between mb-4">

              <div className="w-10 h-10 rounded-xl bg-emerald-50 flex items-center justify-center">
                <Target className="w-5 h-5 text-emerald-600" />
              </div>

              <span className="text-xs font-medium text-slate-400">
                ANALYSIS
              </span>

            </div>

            <p className="text-2xl font-bold text-slate-900">
              {resume ? "Ready" : "—"}
            </p>

            <p className="text-sm text-slate-500 mt-1">
              Resume analysis
            </p>

          </div>

          <div className="bg-white border border-slate-200 rounded-2xl p-5">

            <div className="flex items-center justify-between mb-4">

              <div className="w-10 h-10 rounded-xl bg-amber-50 flex items-center justify-center">
                <BriefcaseBusiness className="w-5 h-5 text-amber-600" />
              </div>

              <span className="text-xs font-medium text-slate-400">
                JOB MATCHING
              </span>

            </div>

            <p className="text-2xl font-bold text-slate-900">
              —
            </p>

            <p className="text-sm text-slate-500 mt-1">
              No jobs analyzed yet
            </p>

          </div>

        </div>

        {/* Alerts */}
        {success && (
          <div className="mb-6 flex items-center justify-between rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3">

            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 text-emerald-600" />

              <p className="text-sm font-medium text-emerald-700">
                {success}
              </p>
            </div>

            <button onClick={() => setSuccess("")}>
              <X className="w-4 h-4 text-emerald-600" />
            </button>

          </div>
        )}

        {error && (
          <div className="mb-6 rounded-xl border border-red-200 bg-red-50 px-4 py-3">

            <p className="text-sm font-medium text-red-600">
              {error}
            </p>

          </div>
        )}

        {/* Resume Section */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

          {/* Upload */}
          <div className="lg:col-span-2 bg-white border border-slate-200 rounded-2xl p-6">

            <div className="flex items-start justify-between mb-6">

              <div>
                <h3 className="text-lg font-semibold text-slate-900">
                  Resume
                </h3>

                <p className="text-sm text-slate-500 mt-1">
                  Upload your latest resume to unlock AI-powered analysis.
                </p>
              </div>

              <div className="w-10 h-10 rounded-xl bg-indigo-50 flex items-center justify-center">
                <Upload className="w-5 h-5 text-indigo-600" />
              </div>

            </div>

            <div
              onDragOver={(event) => {
                event.preventDefault();
                setDragging(true);
              }}
              onDragLeave={() => setDragging(false)}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current?.click()}
              className={`border-2 border-dashed rounded-2xl p-10 text-center cursor-pointer transition ${
                dragging
                  ? "border-indigo-500 bg-indigo-50"
                  : "border-slate-300 hover:border-indigo-400 hover:bg-slate-50"
              }`}
            >

              <input
                ref={fileInputRef}
                type="file"
                accept="application/pdf"
                onChange={handleFileSelect}
                className="hidden"
              />

              <div className="w-14 h-14 mx-auto rounded-2xl bg-indigo-50 flex items-center justify-center mb-4">
                {uploading ? (
                  <Loader2 className="w-7 h-7 text-indigo-600 animate-spin" />
                ) : (
                  <Upload className="w-7 h-7 text-indigo-600" />
                )}
              </div>

              <h4 className="font-semibold text-slate-800">
                {uploading
                  ? "Uploading your resume..."
                  : "Upload your resume"}
              </h4>

              <p className="text-sm text-slate-500 mt-2">
                Drag and drop your PDF here or click to browse
              </p>

              <p className="text-xs text-slate-400 mt-3">
                PDF files only
              </p>

            </div>

            {resumes.length > 0 && (
              <div className="mt-6">
                <h4 className="text-sm font-semibold text-slate-900 mb-3">
                  Your resumes
                </h4>

                <ul className="space-y-3">
                  {resumes.map((item) => (
                    <li
                      key={item.id}
                      className="flex flex-wrap items-center justify-between gap-4 border border-slate-200 rounded-2xl p-4"
                    >
                      <div className="flex items-center gap-4 min-w-0">
                        <div className="w-11 h-11 shrink-0 rounded-xl bg-indigo-50 flex items-center justify-center">
                          <FileText className="w-5 h-5 text-indigo-600" />
                        </div>

                        <div className="min-w-0">
                          <p className="font-semibold text-slate-900 break-words">
                            {item.filename}
                          </p>

                          {item.uploaded_at && (
                            <p className="text-xs text-slate-500 mt-1">
                              Uploaded{" "}
                              {new Date(item.uploaded_at).toLocaleString()}
                            </p>
                          )}
                        </div>
                      </div>

                      <button
                        onClick={() =>
                          navigate(`/resume-analysis/${item.id}`)
                        }
                        className="flex items-center gap-2 px-4 py-2.5 rounded-xl
                                   bg-indigo-600 text-white text-sm font-medium
                                   hover:bg-indigo-700 transition"
                      >
                        Analyze
                        <ArrowRight className="w-4 h-4" />
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            )}

          </div>

          {/* Quick Actions */}
          <div className="bg-slate-900 rounded-2xl p-6 text-white">

            <div className="w-11 h-11 rounded-xl bg-white/10 flex items-center justify-center mb-5">
              <Sparkles className="w-5 h-5 text-indigo-300" />
            </div>

            <h3 className="text-lg font-semibold">
              Career Intelligence
            </h3>

            <p className="text-sm text-slate-400 mt-2 leading-6">
              Use AI to understand your strengths, identify skill gaps,
              and prepare for the roles you want.
            </p>

            <div className="mt-6 space-y-3">

              <button
                onClick={() => {
                  if (resume) {
                    navigate(`/resume-analysis/${resume.id}`);
                  }
                }}
                disabled={!resume}
                className="w-full flex items-center justify-between
                           px-4 py-3 rounded-xl bg-white/10
                           hover:bg-white/15 transition
                           disabled:opacity-40 disabled:cursor-not-allowed"
              >
                <span className="text-sm">
                  Analyze Resume
                </span>

                <ArrowRight className="w-4 h-4" />
              </button>

              <button
                onClick={() =>
                    navigate(
                        resume
                        ? `/job-matching?resume_id=${resume.id}`
                        : "/job-matching"
                    )
                    }
                className="w-full flex items-center justify-between
                           px-4 py-3 rounded-xl bg-white/10
                           hover:bg-white/15 transition"
              >
                <span className="text-sm">
                  Match a Job
                </span>

                <ArrowRight className="w-4 h-4" />
              </button>

            </div>

          </div>

        </div>

        {/* How it works */}
        <div className="mt-8">

          <h3 className="text-lg font-semibold text-slate-900 mb-4">
            How CareerCopilot works
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">

            <div className="bg-white border border-slate-200 rounded-2xl p-5">

              <div className="text-sm font-semibold text-indigo-600 mb-3">
                01
              </div>

              <h4 className="font-semibold text-slate-900">
                Upload your resume
              </h4>

              <p className="text-sm text-slate-500 mt-2 leading-6">
                CareerCopilot extracts the relevant information from
                your resume.
              </p>

            </div>

            <div className="bg-white border border-slate-200 rounded-2xl p-5">

              <div className="text-sm font-semibold text-indigo-600 mb-3">
                02
              </div>

              <h4 className="font-semibold text-slate-900">
                Understand your skills
              </h4>

              <p className="text-sm text-slate-500 mt-2 leading-6">
                AI identifies your strengths and highlights areas
                where your profile can improve.
              </p>

            </div>

            <div className="bg-white border border-slate-200 rounded-2xl p-5">

              <div className="text-sm font-semibold text-indigo-600 mb-3">
                03
              </div>

              <h4 className="font-semibold text-slate-900">
                Match your next opportunity
              </h4>

              <p className="text-sm text-slate-500 mt-2 leading-6">
                Compare your profile against real job descriptions
                and discover the skills you need.
              </p>

            </div>

          </div>

        </div>

      </main>
    </div>
  );
}

export default Dashboard;