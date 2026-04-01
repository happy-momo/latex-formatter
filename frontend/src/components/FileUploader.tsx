import React from 'react';
import type { UploadProps } from 'antd';

interface FileUploaderProps {
  texFile: File | null;
  docxFile: File | null;
  onTexFileChange: (file: File | null) => void;
  onDocxFileChange: (file: File | null) => void;
  disabled?: boolean;
}

const FileUploader: React.FC<FileUploaderProps> = ({
  texFile,
  docxFile,
  onTexFileChange,
  onDocxFileChange,
  disabled = false,
}) => {
  const handleTexUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0] || null;
    onTexFileChange(file);
  };

  const handleDocxUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0] || null;
    onDocxFileChange(file);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div>
        <label style={{ display: 'block', marginBottom: '8px', fontWeight: 'bold' }}>
          1. 上传 LaTeX 模板文件 (.tex)
        </label>
        <input
          type="file"
          accept=".tex"
          onChange={handleTexUpload}
          disabled={disabled}
          style={{ width: '100%' }}
        />
        {texFile && (
          <div style={{ marginTop: '4px', color: '#52c41a' }}>
            已选择：{texFile.name}
          </div>
        )}
      </div>

      <div>
        <label style={{ display: 'block', marginBottom: '8px', fontWeight: 'bold' }}>
          2. 上传 Word 文档文件 (.docx)
        </label>
        <input
          type="file"
          accept=".docx"
          onChange={handleDocxUpload}
          disabled={disabled}
          style={{ width: '100%' }}
        />
        {docxFile && (
          <div style={{ marginTop: '4px', color: '#52c41a' }}>
            已选择：{docxFile.name}
          </div>
        )}
      </div>
    </div>
  );
};

export default FileUploader;
