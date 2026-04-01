import axios from 'axios';
import type { ConvertResponse, ErrorResponse } from '../types';

const api = axios.create({
  baseURL: '/api',
  timeout: 60000, // 60 秒超时
});

/**
 * 上传文件并触发转换
 */
export async function uploadAndConvert(
  texFile: File,
  docxFile: File
): Promise<ConvertResponse> {
  const formData = new FormData();
  formData.append('tex_file', texFile);
  formData.append('docx_file', docxFile);

  try {
    const response = await api.post<ConvertResponse>('/convert', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    return response.data;
  } catch (error: any) {
    // 提取详细的错误信息
    if (error.response?.data?.detail) {
      throw new Error(error.response.data.detail);
    }
    if (error.response?.status === 422) {
      throw new Error('文件格式不正确，请确保上传有效的 .tex 和 .docx 文件');
    }
    throw error;
  }
}

/**
 * 下载转换后的文件
 */
export async function downloadFile(filename: string): Promise<Blob> {
  const response = await api.get(`/download/${filename}`, {
    responseType: 'blob',
  });

  return response.data;
}

/**
 * 触发文件清理
 */
export async function cleanupFiles(hours: number = 1): Promise<{ cleaned_files: number }> {
  const response = await api.post('/cleanup', null, {
    params: { hours },
  });

  return response.data;
}
