import axiosInstance from "@/lib/axios"
import type {
  ApiResponse,
  PaginatedResponse,
  Customer,
  CustomerCreate,
  CustomerProfile,
} from "@/types/api"

export const customerApi = {
  listCustomers: (params?: { page?: number; limit?: number; search?: string }) =>
    axiosInstance.get<ApiResponse<PaginatedResponse<Customer>>>("/customers", { params }),

  getCustomer: (id: string) =>
    axiosInstance.get<ApiResponse<Customer>>(`/customers/${id}`),

  createCustomer: (customer: CustomerCreate) =>
    axiosInstance.post<ApiResponse<Customer>>("/customers", customer),

  updateCustomer: (id: string, customer: Partial<CustomerCreate>) =>
    axiosInstance.put<ApiResponse<Customer>>(`/customers/${id}`, customer),

  deleteCustomer: (id: string) =>
    axiosInstance.delete<ApiResponse<null>>(`/customers/${id}`),

  getProfile: (id: string) =>
    axiosInstance.get<ApiResponse<CustomerProfile>>(`/customers/${id}/profile`),

  generateProfile: (id: string) =>
    axiosInstance.post<ApiResponse<CustomerProfile>>(`/customers/${id}/profile/generate`, {}),
}

export default customerApi
