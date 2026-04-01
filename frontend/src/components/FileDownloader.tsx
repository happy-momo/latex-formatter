import React from 'react';
import { Button, message } from 'antd';
import { DownloadOutlined } from '@ant-design/icons';

interface FileDownloaderProps {
  downloadUrl: string;
  filename: string;
}

const FileDownloader: React.FC<FileDownloaderProps> = ({ downloadUrl, filename }) => {
  const handleDownload = async () => {
    try {
      const response = await fetch(downloadUrl);
      if (!response.ok) {
        throw new Error('下载失败');
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);

      message.success('下载已开始');
    } catch (error) {
      message.error('下载失败：' + (error as Error).message);
    }
  };

  return (
    <div style={{ textAlign: 'center', padding: '24px' }}>
      <div style={{ marginBottom: '16px', fontSize: '16px' }}>
        转换完成！文件：<strong>{filename}</strong>
      </div>
      <Button
        type="primary"
        size="large"
        icon={<DownloadOutlined />}
        onClick={handleDownload}
      >
        下载转换后的文件
      </Button>
    </div>
  );
};

export default FileDownloader;
