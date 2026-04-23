import axiosInstance from "@/lib/axios"
import type {
  ApiResponse,
  IntentResult,
  SentimentResult,
  SuggestionResult,
  VisionResult,
  SpeechResult,
  DocumentResult,
  OCRResult,
  VideoAnalysisResult,
  IntentConfig,
  PromptTemplate,
} from "@/types/api"

export const aiApi = {
  recognizeIntent: (message: string, language?: string) =>
    axiosInstance.post<ApiResponse<IntentResult>>("/ai/intent", { message, language }),

  getSuggestion: (message: string, session_id?: string) =>
    axiosInstance.post<ApiResponse<SuggestionResult>>("/ai/suggest", { message, session_id }),

  analyzeSentiment: (message: string) =>
    axiosInstance.post<ApiResponse<SentimentResult>>("/ai/sentiment", { message }),

  analyzeVision: (image_url: string, prompt?: string) =>
    axiosInstance.post<ApiResponse<VisionResult>>("/ai/vision", { image_url, prompt }),

  transcribeSpeech: (audio_url: string, language?: string) =>
    axiosInstance.post<ApiResponse<SpeechResult>>("/ai/speech", { audio_url, language }),

  parseDocument: (file_url: string, file_type: string) =>
    axiosInstance.post<ApiResponse<DocumentResult>>("/ai/document", { file_url, file_type }),

  extractOCR: (image_url: string, language?: string) =>
    axiosInstance.post<ApiResponse<OCRResult>>("/ai/ocr", { image_url, language }),

  analyzeVideo: (video_url: string, analysis_type?: string) =>
    axiosInstance.post<ApiResponse<VideoAnalysisResult>>("/ai/video-analysis", { video_url, analysis_type }),

  getIntentConfig: () =>
    axiosInstance.get<ApiResponse<IntentConfig>>("/ai/intent/config"),

  updateIntentConfig: (config: Partial<IntentConfig>) =>
    axiosInstance.put<ApiResponse<IntentConfig>>("/ai/intent/config", config),

  getPrompts: (params?: { type?: string; page?: number; limit?: number }) =>
    axiosInstance.get<ApiResponse<{ items: PromptTemplate[]; total: number }>>("/ai/prompts", { params }),

  createPrompt: (prompt: Omit<PromptTemplate, "id" | "created_at" | "version">) =>
    axiosInstance.post<ApiResponse<PromptTemplate>>("/ai/prompts", prompt),

  updatePrompt: (id: string, prompt: Partial<PromptTemplate>) =>
    axiosInstance.put<ApiResponse<PromptTemplate>>(`/ai/prompts/${id}`, prompt),

  deletePrompt: (id: string) =>
    axiosInstance.delete<ApiResponse<null>>(`/ai/prompts/${id}`),
}

export default aiApi
