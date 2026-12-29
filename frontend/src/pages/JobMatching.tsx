import { useEffect, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import {
  ArrowLeft,
  BriefcaseBusiness,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  Target,
  TrendingUp,
  BookOpen,
  Loader2,
  FileText,
} from "lucide-react";
import api, {
  describeSources,
  fetchResumes,
  getErrorMessage,
} from "../services/api";
import type { Resume } from "../services/api";

interface JobMatchResult {
  resume_id: number;
  filename: string;
  match_score: number;
  resume_skills: string[];
  required_skills: string[];
  preferred_skills: string[];
  matched_required_skills: string[];
  missing_required_skills: string[];
  matched_preferred_skills: string[];
  missing_preferred_skills: string[];
  rag_guidance: Record<string, string>;
  guidance_sources: Record<string, string[]>;
  guidance_errors: Record<string, string>;
}

function JobMatching() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  const [resumeId, setResumeId] = useState(
    searchParams.get("resume_id") || ""
  );
  const [resumes, setResumes] = useState<Resume[] | null>(null);
  const [jobDescription, setJobDescription] = useState("");
  const [result, setResult] = useState<JobMatchResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!localStorage.getItem("access_token")) {
      navigate("/login");
      return;
    }

    fetchResumes()
      .then((items) => {
        setResumes(items);
        // Keep the resume from the link if it exists, otherwise use the newest
        setResumeId((current) =>
          items.some((item) => String(item.id) === current)
            ? current
            : String(items[0]?.id ?? "")
        );
      })
      .catch((err) =>
        setError(getErrorMessage(err, "Unable to load your resumes."))
      );
  }, [navigate]);

  const analyzeJob = async (event: React.FormEvent) => {
    event.preventDefault();

    setError("");
    setResult(null);

    if (!resumeId || Number(resumeId) <= 0) {
      setError("Please choose a resume.");
      return;
    }

    if (jobDescription.trim().length < 50) {
      setError(
        "Please paste a complete job description (at least 50 characters)."
      );
      return;
    }

    const token = localStorage.getItem("access_token");

    if (!token) {
      navigate("/login");
      return;
    }

    setLoading(true);

    try {
      const response = await api.post(
        "/job/analyze",
        {
          resume_id: Number(resumeId),
          job_description: jobDescription.trim(),
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      setResult(response.data);
    } catch (err) {
      console.error("Job matching failed:", err);

      setError(
        getErrorMessage(err, "Job matching failed. Please try again.")
      );
    } finally {
      setLoading(false);
    }
  };

  const score = result
    ? Math.max(0, Math.min(100, result.match_score))
    : 0;

  const SkillList = ({
    skills,
    type,
    emptyMessage,
  }: {
    skills: string[];
    type: "matched" | "missing" | "neutral";
    emptyMessage: string;
  }) => {
    const colors = {
      matched: "bg-emerald-50 text-emerald-700 border-emerald-200",
      missing: "bg-amber-50 text-amber-700 border-amber-200",
      neutral: "bg-slate-50 text-slate-700 border-slate-200",
    };

    if (!skills?.length) {
      return (
        <p className="text-sm text-slate-400">{emptyMessage}</p>
      );
    }

    return (
      <div className="flex flex-wrap gap-2">
        {skills.map((skill) => (
          <span
            key={skill}
            className={`px-3 py-1.5 rounded-lg border text-sm ${colors[type]}`}
          >
            {skill}
          </span>
        ))}
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="h-16 bg-white border-b border-slate-200 px-5 sm:px-8 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate("/dashboard")}
            aria-label="Back to dashboard"
            className="w-9 h-9 rounded-xl border border-slate-200 flex items-center justify-center hover:bg-slate-50"
          >
            <ArrowLeft size={18} />
          </button>

          <div className="w-9 h-9 rounded-xl bg-indigo-600 flex items-center justify-center">
            <Sparkles className="text-white" size={20} />
          </div>

          <div>
            <h1 className="font-bold text-slate-900">
              Career<span className="text-indigo-600">Copilot</span>
            </h1>
            <p className="text-xs text-slate-400">
              Job Match Intelligence
            </p>
          </div>
        </div>

        <button
          onClick={() => {
            localStorage.removeItem("access_token");
            navigate("/login");
          }}
          className="text-sm text-slate-500 hover:text-slate-900"
        >
          Logout
        </button>
      </header>

      <main className="max-w-7xl mx-auto px-5 sm:px-8 py-8">
        {/* Page heading */}
        <div className="mb-8">
          <p className="text-sm font-semibold text-indigo-600 mb-2">
            CAREER INTELLIGENCE
          </p>

          <h2 className="text-3xl font-bold text-slate-900">
            Find your fit.
          </h2>

          <p className="text-slate-500 mt-2 max-w-2xl">
            Compare your resume with a real job description. Discover
            your strengths, identify skill gaps, and plan what to learn next.
          </p>
        </div>

        {/* Input form */}
        <form
          onSubmit={analyzeJob}
          className="bg-white border border-slate-200 rounded-2xl p-5 sm:p-7 mb-6"
        >
          <div className="flex items-center gap-3 mb-6">
            <div className="w-11 h-11 rounded-xl bg-indigo-50 flex items-center justify-center">
              <BriefcaseBusiness className="text-indigo-600" size={22} />
            </div>

            <div>
              <h3 className="font-semibold text-slate-900">
                Analyze a job opportunity
              </h3>
              <p className="text-sm text-slate-500">
                Add your resume and the job description below.
              </p>
            </div>
          </div>

          <div className="mb-5">
            <label
              htmlFor="resumeId"
              className="block text-sm font-medium text-slate-700 mb-2"
            >
              Resume
            </label>

            <select
              id="resumeId"
              required
              disabled={!resumes?.length}
              value={resumeId}
              onChange={(event) => setResumeId(event.target.value)}
              className="w-full sm:max-w-md px-4 py-3 rounded-xl border border-slate-300 bg-white outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            >
              {!resumes?.length && (
                <option value="">
                  {resumes ? "No resumes yet" : "Loading resumes..."}
                </option>
              )}

              {resumes?.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.filename}
                  {item.uploaded_at &&
                    ` (${new Date(item.uploaded_at).toLocaleString()})`}
                </option>
              ))}
            </select>

            {resumes?.length === 0 && (
              <p className="text-sm text-slate-500 mt-2">
                <Link to="/dashboard" className="font-medium text-indigo-600">
                  Upload a resume
                </Link>{" "}
                before matching a job.
              </p>
            )}
          </div>

          <div className="mb-5">
            <label
              htmlFor="jobDescription"
              className="block text-sm font-medium text-slate-700 mb-2"
            >
              Job description
            </label>

            <textarea
              id="jobDescription"
              required
              minLength={50}
              rows={9}
              value={jobDescription}
              onChange={(event) =>
                setJobDescription(event.target.value)
              }
              placeholder={`Paste the job description here...\n\nInclude the responsibilities, required skills, preferred qualifications, and technologies mentioned in the listing.`}
              className="w-full px-4 py-3 rounded-xl border border-slate-300 outline-none resize-y focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />

            <div className="flex justify-between gap-3 mt-2">
              <p className="text-xs text-slate-400">
                Paste the actual job listing for a more useful comparison.
              </p>

              <span className="text-xs text-slate-400 shrink-0">
                {jobDescription.length} characters
              </span>
            </div>
          </div>

          {error && (
            <div className="flex items-start gap-3 p-4 mb-5 rounded-xl border border-red-200 bg-red-50">
              <AlertCircle
                size={19}
                className="text-red-600 shrink-0 mt-0.5"
              />
              <p className="text-sm text-red-700">{error}</p>
            </div>
          )}

          <button
            type="submit"
            disabled={loading || !resumeId}
            className="w-full sm:w-auto px-6 py-3 rounded-xl bg-indigo-600 text-white font-medium flex items-center justify-center gap-2 hover:bg-indigo-700 transition disabled:opacity-60 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Analyzing job...
              </>
            ) : (
              <>
                <Sparkles size={18} />
                Analyze Match
              </>
            )}
          </button>
        </form>

        {/* Initial state */}
        {!result && !loading && (
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            {[
              {
                icon: Target,
                title: "Match score",
                description:
                  "See how your resume aligns with the job's skills.",
              },
              {
                icon: CheckCircle2,
                title: "Skill comparison",
                description:
                  "Separate matched skills from missing requirements.",
              },
              {
                icon: BookOpen,
                title: "Learning guidance",
                description:
                  "Get guidance for skills you could develop next.",
              },
            ].map((item) => (
              <div
                key={item.title}
                className="bg-white border border-slate-200 rounded-2xl p-5"
              >
                <item.icon
                  size={22}
                  className="text-indigo-600 mb-4"
                />
                <h3 className="font-semibold text-slate-900">
                  {item.title}
                </h3>
                <p className="text-sm text-slate-500 leading-6 mt-2">
                  {item.description}
                </p>
              </div>
            ))}
          </div>
        )}

        {/* Results */}
        {result && (
          <div className="space-y-6">
            {/* Score */}
            <section className="bg-slate-900 rounded-2xl p-6 sm:p-8 text-white">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-6">
                <div>
                  <p className="text-sm text-slate-400">
                    JOB MATCH SCORE
                  </p>

                  <div className="flex items-baseline gap-2 mt-2">
                    <h3 className="text-5xl font-bold">
                      {score.toFixed(1)}%
                    </h3>
                    <span className="text-sm text-slate-400">
                      match
                    </span>
                  </div>

                  <p className="text-sm text-slate-300 mt-3">
                    Resume: {result.filename}
                  </p>

                  <p className="text-xs text-slate-400 mt-1">
                    Resume ID: {result.resume_id}
                  </p>
                </div>

                <div className="w-full sm:w-64">
                  <div className="flex justify-between text-xs text-slate-400 mb-2">
                    <span>Overall alignment</span>
                    <span>{score.toFixed(1)}%</span>
                  </div>

                  <div className="h-3 bg-white/10 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-indigo-400 rounded-full transition-all duration-700"
                      style={{ width: `${score}%` }}
                    />
                  </div>

                  <div className="flex items-center gap-2 mt-4 text-sm text-slate-300">
                    <TrendingUp size={17} className="text-indigo-300" />
                    Required skills carry more weight in this score.
                  </div>
                </div>
              </div>
            </section>

            {/* Summary cards */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="bg-white border border-slate-200 rounded-2xl p-5">
                <p className="text-sm text-slate-500">
                  Skills detected in resume
                </p>
                <p className="text-3xl font-bold text-slate-900 mt-2">
                  {result.resume_skills.length}
                </p>
              </div>

              <div className="bg-white border border-slate-200 rounded-2xl p-5">
                <p className="text-sm text-slate-500">
                  Required skills matched
                </p>
                <p className="text-3xl font-bold text-emerald-600 mt-2">
                  {result.matched_required_skills.length}
                  <span className="text-base text-slate-400 font-normal">
                    {" "}
                    / {result.required_skills.length}
                  </span>
                </p>
              </div>

              <div className="bg-white border border-slate-200 rounded-2xl p-5">
                <p className="text-sm text-slate-500">
                  Preferred skills matched
                </p>
                <p className="text-3xl font-bold text-indigo-600 mt-2">
                  {result.matched_preferred_skills.length}
                  <span className="text-base text-slate-400 font-normal">
                    {" "}
                    / {result.preferred_skills.length}
                  </span>
                </p>
              </div>
            </div>

            {/* Required skills */}
            <section className="bg-white border border-slate-200 rounded-2xl p-6">
              <div className="flex items-center gap-3 mb-5">
                <div className="w-10 h-10 rounded-xl bg-indigo-50 flex items-center justify-center">
                  <Target className="text-indigo-600" size={20} />
                </div>

                <div>
                  <h3 className="font-semibold text-slate-900">
                    Required skills
                  </h3>
                  <p className="text-sm text-slate-500">
                    The key skills identified in the job description.
                  </p>
                </div>
              </div>

              <div className="space-y-5">
                <div>
                  <p className="text-sm font-medium text-emerald-700 mb-3">
                    <CheckCircle2 size={15} className="inline mr-2" />
                    Matched
                  </p>
                  <SkillList
                    skills={result.matched_required_skills}
                    type="matched"
                    emptyMessage="No required skills matched."
                  />
                </div>

                <div>
                  <p className="text-sm font-medium text-amber-700 mb-3">
                    <AlertCircle size={15} className="inline mr-2" />
                    Missing
                  </p>
                  <SkillList
                    skills={result.missing_required_skills}
                    type="missing"
                    emptyMessage="No missing required skills detected."
                  />
                </div>
              </div>
            </section>

            {/* Preferred skills */}
            <section className="bg-white border border-slate-200 rounded-2xl p-6">
              <h3 className="font-semibold text-slate-900">
                Preferred skills
              </h3>

              <p className="text-sm text-slate-500 mt-1 mb-5">
                Additional skills that could strengthen your application.
              </p>

              <div className="space-y-5">
                <div>
                  <p className="text-sm font-medium text-emerald-700 mb-3">
                    Matched
                  </p>
                  <SkillList
                    skills={result.matched_preferred_skills}
                    type="matched"
                    emptyMessage="No preferred skills matched."
                  />
                </div>

                <div>
                  <p className="text-sm font-medium text-amber-700 mb-3">
                    Missing
                  </p>
                  <SkillList
                    skills={result.missing_preferred_skills}
                    type="missing"
                    emptyMessage="No missing preferred skills detected."
                  />
                </div>
              </div>
            </section>

            {/* Resume skills */}
            <section className="bg-white border border-slate-200 rounded-2xl p-6">
              <div className="flex items-center gap-3 mb-5">
                <FileText size={21} className="text-indigo-600" />
                <div>
                  <h3 className="font-semibold text-slate-900">
                    Skills detected in your resume
                  </h3>
                  <p className="text-sm text-slate-500">
                    Skills extracted for comparison.
                  </p>
                </div>
              </div>

              <SkillList
                skills={result.resume_skills}
                type="neutral"
                emptyMessage="No skills were detected."
              />
            </section>

            {Object.keys(result.guidance_errors).length > 0 && (
              <p role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
                Learning guidance failed for{" "}
                {Object.keys(result.guidance_errors).join(", ")}.{" "}
                {Object.values(result.guidance_errors)[0]}
              </p>
            )}

            {/* RAG guidance */}
            {Object.keys(result.rag_guidance || {}).length > 0 && (
              <section className="bg-white border border-slate-200 rounded-2xl overflow-hidden">
                <div className="p-6 border-b border-slate-200 flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-emerald-50 flex items-center justify-center">
                    <BookOpen size={21} className="text-emerald-600" />
                  </div>

                  <div>
                    <h3 className="font-semibold text-slate-900">
                      Learning guidance
                    </h3>
                    <p className="text-sm text-slate-500">
                      Guidance for skills identified as gaps.
                    </p>
                  </div>
                </div>

                <div className="p-6 grid grid-cols-1 md:grid-cols-2 gap-4">
                  {Object.entries(result.rag_guidance).map(
                    ([skill, guidance]) => (
                      <div
                        key={skill}
                        className="border border-slate-200 rounded-xl p-5"
                      >
                        <h4 className="font-semibold text-slate-900 mb-2">
                          {skill}
                        </h4>

                        <p className="text-sm text-slate-600 leading-6 whitespace-pre-line">
                          {String(guidance)
                            .replace(/^#{1,6}\s+/gm, "")
                            .replace(/\*\*(.*?)\*\*/g, "$1")
                            .replace(/\*(.*?)\*/g, "$1")
                            .replace(/^\s*[-*]\s+/gm, "• ")
                            .replace(/^---+$/gm, "")
                            .trim()}
                        </p>

                        <p className="mt-4 text-xs text-slate-500">
                          {describeSources(result.guidance_sources[skill])}
                        </p>
                      </div>
                    )
                  )}
                </div>
              </section>
            )}

            <button
              onClick={() => {
                setResult(null);
                setError("");
              }}
              className="px-5 py-3 rounded-xl border border-slate-300 bg-white text-slate-700 text-sm font-medium hover:bg-slate-50"
            >
              Analyze another job
            </button>
          </div>
        )}
      </main>
    </div>
  );
}

export default JobMatching;