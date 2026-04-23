import axiosInstance from "@/lib/axios"
import type {
  ApiResponse,
  ComplianceReport,
  MaskingConfig,
  Consent,
} from "@/types/api"

export const complianceApi = {
  getReports: (params?: { page?: number; limit?: number; report_type?: string }) =>
    axiosInstance.get<ApiResponse<{ items: ComplianceReport[]; total: number }>>("/compliance/reports", { params }),

  runCheck: (check_type?: string) =>
    axiosInstance.post<ApiResponse<ComplianceReport>>("/compliance/checks", { check_type }),

  getMaskingConfig: () =>
    axiosInstance.get<ApiResponse<MaskingConfig>>("/compliance/masking-config"),

  updateMaskingConfig: (config: Partial<MaskingConfig>) =>
    axiosInstance.put<ApiResponse<MaskingConfig>>("/compliance/masking-config", config),

  getConsents: (params?: { page?: number; limit?: number; consent_type?: string }) =>
    axiosInstance.get<ApiResponse<{ items: Consent[]; total: number }>>("/compliance/consents", { params }),

  createConsent: (data: Omit<Consent, "id">) =>
    axiosInstance.post<ApiResponse<Consent>>("/compliance/consents", data),

  revokeConsent: (id: string) =>
    axiosInstance.delete<ApiResponse<null>>(`/compliance/consents/${id}`),
}

export default complianceApi
