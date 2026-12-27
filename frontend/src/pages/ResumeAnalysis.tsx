import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  ArrowLeft,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  BookOpen,
  FileText,
  Loader2,
  Target,
  TrendingUp,
} from "lucide-react";
import api, { describeSources, getErrorMessage } from "../services/api";

interface AnalysisResult {
  resume_id: number;
  filename: string;
  text_length: number;
  target_role: string;
  required_skills: string[];
  found_skills: string[];
  missing_skills: string[];
  recommendations: string[];
  ai_analysis: string | null;
  ai_error: string | null;
  rag_guidance: Record<string, string>;
  guidance_sources: Record<string, string[]>;
  guidance_errors: Record<string, string>;
}

const cleanMarkdown = (text: string) =>
  text
    .replace(/^#{1,6}\s+/gm, "")
    .replace(/\*\*(.*?)\*\*/g, "$1")
    .replace(/^\s*[-*]\s+/gm, "• ")
    .replace(/\*(.*?)\*/g, "$1")
    .replace(/^---+$/gm, "")
    .trim();

const ROLES = [
  "Software Developer",
  "Data Scientist",
  "Machine Learning Engineer",
  "Computer Vision Engineer",
  "Data Engineer",
  "Cloud Engineer",
  "DevOps Engineer",
  "Web Developer",
  "Robotics Software Engineer",
  "Database Administrator (DBA)",
  "QA (Quality Assurance) Automation Engineer",
  "Cybersecurity Analyst",
];

function ResumeAnalysis() {
  const navigate = useNavigate();
  const { resumeId } = useParams();

  const [targetRole, setTargetRole] = useState(
    "Machine Learning Engineer"
  );

  const [result, setResult] = useState<AnalysisResult | null>(null);

  const [loading, setLoading] = useState(false);
  const [pageLoading, setPageLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = localStorage.getItem("access_token");

    if (!token) {
      navigate("/login");
      return;
    }

    setPageLoading(false);
  }, [navigate]);

  const analyzeResume = async () => {
    if (!resumeId) {
      setError("No resume was selected.");
      return;
    }

    const token = localStorage.getItem("access_token");

    if (!token) {
      navigate("/login");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await api.post(
        `/resume/analyze/${resumeId}`,
        {
          target_role: targetRole,
        },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      setResult(response.data);
    } catch (error) {
      console.error("Resume analysis failed:", error);

      setError(
        getErrorMessage(
          error,
          "Unable to analyze the resume. Please try again."
        )
      );
    } finally {
      setLoading(false);
    }
  };

  const matchPercentage = useMemo(() => {
    if (!result || result.required_skills.length === 0) {
      return 0;
    }

    return Math.round(
      (result.found_skills.length /
        result.required_skills.length) *
        100
    );
  }, [result]);

  if (pageLoading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <Loader2 className="w-8 h-8 text-indigo-600 animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50">

      {/* Navbar */}
      <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-6 lg:px-8">

        <div className="flex items-center gap-3">

          <button
            onClick={() => navigate("/dashboard")}
            className="w-9 h-9 rounded-xl border border-slate-200
                       flex items-center justify-center
                       hover:bg-slate-50 transition"
          >
            <ArrowLeft className="w-4 h-4 text-slate-600" />
          </button>

          <div className="w-9 h-9 rounded-xl bg-indigo-600 flex items-center justify-center">
            <Sparkles className="w-5 h-5 text-white" />
          </div>

          <div>
            <h1 className="font-bold text-slate-900">
              Career<span className="text-indigo-600">Copilot</span>
            </h1>

            <p className="text-xs text-slate-400">
              Resume Intelligence
            </p>
          </div>

        </div>

        <button
          onClick={() => navigate("/dashboard")}
          className="text-sm text-slate-500 hover:text-slate-900"
        >
          Dashboard
        </button>

      </header>

      <main className="max-w-7xl mx-auto px-6 lg:px-8 py-8">

        {/* Header */}
        <div className="mb-8">

          <p className="text-sm font-medium text-indigo-600 mb-2">
            RESUME ANALYSIS
          </p>

          <h2 className="text-3xl font-bold text-slate-900">
            Understand your career fit
          </h2>

          <p className="text-slate-500 mt-2 max-w-2xl">
            Compare your resume against the skills expected for your
            target role and get personalized AI-powered recommendations.
          </p>

        </div>

        {/* Configuration */}
        <div className="bg-white border border-slate-200 rounded-2xl p-6 mb-6">

          <div className="flex items-center gap-3 mb-5">

            <div className="w-10 h-10 rounded-xl bg-indigo-50 flex items-center justify-center">
              <Target className="w-5 h-5 text-indigo-600" />
            </div>

            <div>
              <h3 className="font-semibold text-slate-900">
                Choose your target role
              </h3>

              <p className="text-sm text-slate-500">
                We'll evaluate your resume against this role.
              </p>
            </div>

          </div>

          <div className="flex flex-col sm:flex-row gap-4">

            <select
              value={targetRole}
              onChange={(e) => setTargetRole(e.target.value)}
              className="flex-1 px-4 py-3 rounded-xl border border-slate-300
                         bg-white text-slate-800 outline-none
                         focus:border-indigo-500
                         focus:ring-2 focus:ring-indigo-100"
            >
              {ROLES.map((role) => (
                <option key={role} value={role}>
                  {role}
                </option>
              ))}
            </select>

            <button
              onClick={analyzeResume}
              disabled={loading}
              className="px-6 py-3 rounded-xl bg-indigo-600 text-white
                         font-medium flex items-center justify-center gap-2
                         hover:bg-indigo-700 transition
                         disabled:opacity-60 disabled:cursor-not-allowed"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  Analyze Resume
                </>
              )}
            </button>

          </div>

          <div className="flex items-center gap-2 mt-4 text-xs text-slate-400">
            <FileText className="w-4 h-4" />
            Resume ID: {resumeId}
          </div>

        </div>

        {/* Error */}
        {error && (
          <div className="mb-6 flex gap-3 rounded-xl border border-red-200 bg-red-50 p-4">

            <AlertCircle className="w-5 h-5 text-red-500 shrink-0" />

            <div>
              <p className="font-medium text-red-700">
                Analysis unavailable
              </p>

              <p className="text-sm text-red-600 mt-1">
                {error}
              </p>
            </div>

          </div>
        )}

        {/* Empty state */}
        {!result && !loading && !error && (
          <div className="bg-white border border-slate-200 rounded-2xl p-12 text-center">

            <div className="w-16 h-16 mx-auto rounded-2xl bg-indigo-50 flex items-center justify-center mb-5">
              <TrendingUp className="w-8 h-8 text-indigo-600" />
            </div>

            <h3 className="text-xl font-semibold text-slate-900">
              Ready to analyze your resume
            </h3>

            <p className="max-w-md mx-auto text-sm text-slate-500 mt-2">
              Select your target role above and let CareerCopilot
              identify your strengths and skill gaps.
            </p>

          </div>
        )}

        {/* Results */}
        {result && (
          <div className="space-y-6">

            {/* Overview */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

              {/* Score */}
              <div className="bg-slate-900 rounded-2xl p-6 text-white">

                <div className="flex items-center justify-between">

                  <div>
                    <p className="text-sm text-slate-400">
                      Skill Coverage
                    </p>

                    <h3 className="text-4xl font-bold mt-2">
                      {matchPercentage}%
                    </h3>
                  </div>

                  <div className="w-14 h-14 rounded-full border-4 border-indigo-400
                                  flex items-center justify-center">
                    <Target className="w-6 h-6 text-indigo-300" />
                  </div>

                </div>

                <div className="mt-6 h-2 rounded-full bg-white/10 overflow-hidden">
                  <div
                    className="h-full rounded-full bg-indigo-400 transition-all duration-700"
                    style={{
                      width: `${Math.min(matchPercentage, 100)}%`,
                    }}
                  />
                </div>

                <p className="text-xs text-slate-400 mt-3">
                  Based on {result.required_skills.length} skills
                  identified for {result.target_role}.
                </p>

              </div>

              {/* Found */}
              <div className="bg-white border border-slate-200 rounded-2xl p-6">

                <div className="flex items-center gap-3 mb-5">

                  <div className="w-10 h-10 rounded-xl bg-emerald-50 flex items-center justify-center">
                    <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                  </div>

                  <div>
                    <p className="text-sm text-slate-500">
                      Skills Found
                    </p>

                    <p className="text-2xl font-bold text-slate-900">
                      {result.found_skills.length}
                    </p>
                  </div>

                </div>

                <div className="flex flex-wrap gap-2">

                  {result.found_skills.length > 0 ? (
                    result.found_skills.map((skill) => (
                      <span
                        key={skill}
                        className="px-3 py-1.5 rounded-full
                                   bg-emerald-50 text-emerald-700
                                   text-xs font-medium"
                      >
                        {skill}
                      </span>
                    ))
                  ) : (
                    <p className="text-sm text-slate-400">
                      No matching skills found.
                    </p>
                  )}

                </div>

              </div>

              {/* Missing */}
              <div className="bg-white border border-slate-200 rounded-2xl p-6">

                <div className="flex items-center gap-3 mb-5">

                  <div className="w-10 h-10 rounded-xl bg-amber-50 flex items-center justify-center">
                    <AlertCircle className="w-5 h-5 text-amber-600" />
                  </div>

                  <div>
                    <p className="text-sm text-slate-500">
                      Skills to Improve
                    </p>

                    <p className="text-2xl font-bold text-slate-900">
                      {result.missing_skills.length}
                    </p>
                  </div>

                </div>

                <div className="flex flex-wrap gap-2">

                  {result.missing_skills.length > 0 ? (
                    result.missing_skills.map((skill) => (
                      <span
                        key={skill}
                        className="px-3 py-1.5 rounded-full
                                   bg-amber-50 text-amber-700
                                   text-xs font-medium"
                      >
                        {skill}
                      </span>
                    ))
                  ) : (
                    <p className="text-sm text-emerald-600">
                      Great! No missing skills detected.
                    </p>
                  )}

                </div>

              </div>

            </div>

            {/* Required Skills */}
            <div className="bg-white border border-slate-200 rounded-2xl p-6">

              <div className="mb-5">

                <h3 className="text-lg font-semibold text-slate-900">
                  Role Skill Profile
                </h3>

                <p className="text-sm text-slate-500 mt-1">
                  Skills currently evaluated for{" "}
                  <span className="font-medium text-slate-700">
                    {result.target_role}
                  </span>
                </p>

              </div>

              <div className="flex flex-wrap gap-2">

                {result.required_skills.map((skill) => {

                  const found = result.found_skills.some(
                    (item) =>
                      item.toLowerCase() === skill.toLowerCase()
                  );

                  return (
                    <span
                      key={skill}
                      className={`px-3 py-2 rounded-lg text-sm font-medium border ${
                        found
                          ? "bg-emerald-50 border-emerald-200 text-emerald-700"
                          : "bg-slate-50 border-slate-200 text-slate-500"
                      }`}
                    >
                      {skill}
                    </span>
                  );
                })}

              </div>

            </div>

            {/* AI Analysis */}
            <div className="bg-white border border-slate-200 rounded-2xl overflow-hidden">

              <div className="px-6 py-5 border-b border-slate-200 flex items-center gap-3">

                <div className="w-10 h-10 rounded-xl bg-indigo-50 flex items-center justify-center">
                  <Sparkles className="w-5 h-5 text-indigo-600" />
                </div>

                <div>
                  <h3 className="font-semibold text-slate-900">
                    AI Career Analysis
                  </h3>

                  <p className="text-sm text-slate-500">
                    Personalized insights powered by Gemini
                  </p>
                </div>

              </div>

              <div className="p-6">

                {result.ai_analysis ? (
                  <div className="whitespace-pre-wrap text-sm text-slate-600 leading-7">
                    {cleanMarkdown(result.ai_analysis)}
                  </div>
                ) : (
                  <p role="alert" className="text-sm text-red-600">
                    AI analysis failed. {result.ai_error}
                  </p>
                )}

              </div>

            </div>

            {/* RAG Guidance */}
            {Object.keys(result.rag_guidance).length > 0 && (
              <div className="bg-white border border-slate-200 rounded-2xl overflow-hidden">

                <div className="px-6 py-5 border-b border-slate-200 flex items-center gap-3">

                  <div className="w-10 h-10 rounded-xl bg-emerald-50 flex items-center justify-center">
                    <BookOpen className="w-5 h-5 text-emerald-600" />
                  </div>

                  <div>
                    <h3 className="font-semibold text-slate-900">
                      Personalized Learning Guidance
                    </h3>

                    <p className="text-sm text-slate-500">
                      How to start on the skills you are missing
                    </p>
                  </div>

                </div>

                <div className="p-6 grid grid-cols-1 md:grid-cols-2 gap-4">

                  {Object.entries(result.rag_guidance).map(
                    ([skill, guidance]) => (
                      <div
                        key={skill}
                        className="rounded-xl border border-slate-200 p-5"
                      >

                        <div className="flex items-center gap-2 mb-3">

                          <span className="w-2 h-2 rounded-full bg-indigo-500" />

                          <h4 className="font-semibold text-slate-900">
                            {skill}
                          </h4>

                        </div>

                        <div className="text-sm text-slate-600 leading-6 whitespace-pre-line">
                            {cleanMarkdown(guidance)}
                        </div>

                        <p className="mt-4 text-xs text-slate-500">
                          {describeSources(result.guidance_sources[skill])}
                        </p>

                      </div>
                    )
                  )}

                </div>

              </div>
            )}

            {Object.keys(result.guidance_errors).length > 0 && (
              <p role="alert" className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
                Learning guidance failed for{" "}
                {Object.keys(result.guidance_errors).join(", ")}.{" "}
                {Object.values(result.guidance_errors)[0]}
              </p>
            )}

            {/* Recommendations */}
            {result.recommendations.length > 0 && (
              <div className="bg-indigo-50 border border-indigo-100 rounded-2xl p-6">

                <h3 className="font-semibold text-indigo-900">
                  Next steps
                </h3>

                <div className="mt-4 space-y-3">

                  {result.recommendations.map(
                    (recommendation, index) => (
                      <div
                        key={index}
                        className="flex gap-3 text-sm text-indigo-800"
                      >
                        <span className="font-bold">
                          {index + 1}.
                        </span>

                        <span>
                          {recommendation}
                        </span>
                      </div>
                    )
                  )}

                </div>

              </div>
            )}

          </div>
        )}

      </main>
    </div>
  );
}

export default ResumeAnalysis;