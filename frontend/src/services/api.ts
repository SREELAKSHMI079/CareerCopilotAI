import axios from "axios";

const api = axios.create({
  // Set when the frontend is built; see frontend/.env.example
  baseURL: (
    import.meta.env.VITE_API_URL ||
    (import.meta.env.DEV ? "http://127.0.0.1:8000" : "")
  ).replace(/\/+$/, ""),
});

export interface Resume {
  id: number;
  filename: string;
  uploaded_at: string | null;
}

// Newest first
export async function fetchResumes(): Promise<Resume[]> {
  const response = await api.get<Resume[]>("/resumes", {
    headers: {
      Authorization: `Bearer ${localStorage.getItem("access_token")}`,
    },
  });

  return response.data;
}

// A 401 outside the login form means the saved session is no longer valid
api.interceptors.response.use(undefined, (error) => {
  if (
    axios.isAxiosError(error) &&
    error.response?.status === 401 &&
    error.config?.url !== "/login"
  ) {
    localStorage.removeItem("access_token");
    window.location.assign("/login?expired=1");
  }

  return Promise.reject(error);
});

export function describeSources(sources: string[] | undefined): string {
  return sources?.length
    ? `Based on the career knowledge base: ${sources.join(", ")}`
    : "General AI guidance. This skill is not in the career knowledge base yet.";
}

// FastAPI sends a string for most errors, but a list for validation errors
export function getErrorMessage(error: unknown, fallback: string): string {
  if (!axios.isAxiosError(error)) {
    return fallback;
  }

  if (!error.response) {
    return "Could not reach the server. Please try again in a moment.";
  }

  const detail = error.response.data?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail) && typeof detail[0]?.msg === "string") {
    return detail[0].msg.replace(/^Value error, /, "");
  }

  return fallback;
}

export default api;