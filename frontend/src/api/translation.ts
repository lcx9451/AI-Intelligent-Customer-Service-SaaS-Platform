import axiosInstance from "@/lib/axios"
import type {
  ApiResponse,
  TranslateRequest,
  TranslateResult,
  BatchTranslateRequest,
  BatchTranslateResult,
  LanguageDetectionResult,
} from "@/types/api"

export const translationApi = {
  translate: (data: TranslateRequest) =>
    axiosInstance.post<ApiResponse<TranslateResult>>("/translation/translate", data),

  batchTranslate: (data: BatchTranslateRequest) =>
    axiosInstance.post<ApiResponse<BatchTranslateResult>>("/translation/batch-translate", data),

  detectLanguage: (text: string) =>
    axiosInstance.post<ApiResponse<LanguageDetectionResult>>("/translation/detect", { text }),

  speechTranslate: (audio_url: string, source_lang?: string, target_lang?: string) =>
    axiosInstance.post<ApiResponse<unknown>>("/translation/speech-translate", { audio_url, source_lang, target_lang }),

  evaluate: (source_text: string, translated_text: string, source_lang: string, target_lang: string) =>
    axiosInstance.post<ApiResponse<unknown>>("/translation/evaluate", { source_text, translated_text, source_lang, target_lang }),
}

export default translationApi
