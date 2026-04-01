// API 响应类型定义

export interface ConvertResponse {
  success: boolean;
  download_url: string;
  filename: string;
}

export interface ErrorResponse {
  detail: string;
}

export interface UploadState {
  texFile: File | null;
  docxFile: File | null;
}
