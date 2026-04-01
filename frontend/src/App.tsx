import React, { useState } from 'react';
import { Button, Card, message, Progress, Divider } from 'antd';
import { UploadOutlined, CheckCircleOutlined } from '@ant-design/icons';

import FileUploader from './components/FileUploader';
import FileDownloader from './components/FileDownloader';
import { uploadAndConvert } from './services/api';

function App() {
  const [texFile, setTexFile] = useState<File | null>(null);
  const [docxFile, setDocxFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState<{
    downloadUrl: string;
    filename: string;
  } | null>(null);

  const handleConvert = async () => {
    if (!texFile || !docxFile) {
      message.error('请同时上传 LaTeX 模板和 Word 文档');
      return;
    }

    setLoading(true);
    setProgress(10);

    try {
      // 模拟进度更新
      const progressInterval = setInterval(() => {
        setProgress((prev) => Math.min(prev + 10, 80));
      }, 300);

      const response = await uploadAndConvert(texFile, docxFile);

      clearInterval(progressInterval);
      setProgress(100);

      setResult({
        downloadUrl: response.download_url,
        filename: response.filename,
      });

      message.success('转换成功！');
    } catch (error) {
      setProgress(0);
      message.error(
        '转换失败：' + ((error as Error).message || '未知错误')
      );
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setTexFile(null);
    setDocxFile(null);
    setResult(null);
    setProgress(0);
  };

  return (
    <div style={{ maxWidth: '800px', margin: '40px auto', padding: '24px' }}>
      <Card
        title={
          <span>
            <UploadOutlined /> LaTeX-Word 样式转换工具
          </span>
        }
        bordered={false}
        style={{ boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}
      >
        <p style={{ color: '#666', marginBottom: '24px' }}>
          本工具可自动将 LaTeX 模板的样式（页面设置、章节层级、字体格式等）应用到 Word 文档中，
          帮助您快速完成学术论文格式调整。
        </p>

        <Divider orientation="left">上传文件</Divider>

        <FileUploader
          texFile={texFile}
          docxFile={docxFile}
          onTexFileChange={setTexFile}
          onDocxFileChange={setDocxFile}
          disabled={loading}
        />

        <Divider />

        <div style={{ textAlign: 'center', marginTop: '24px' }}>
          <Button
            type="primary"
            size="large"
            onClick={handleConvert}
            loading={loading}
            disabled={!texFile || !docxFile}
            style={{ width: '200px' }}
          >
            开始转换
          </Button>

          {result && (
            <Button
              onClick={handleReset}
              style={{ marginLeft: '16px' }}
              disabled={loading}
            >
              重新上传
            </Button>
          )}
        </div>

        {loading && (
          <div style={{ marginTop: '24px' }}>
            <Progress
              percent={progress}
              strokeColor={progress === 100 ? '#52c41a' : '#1890ff'}
            />
            <p style={{ textAlign: 'center', marginTop: '8px', color: '#999' }}>
              {progress < 50
                ? '正在解析 LaTeX 模板...'
                : progress < 100
                ? '正在应用样式到 Word 文档...'
                : '转换完成！'}
            </p>
          </div>
        )}

        {result && (
          <>
            <Divider orientation="left">
              <CheckCircleOutlined style={{ color: '#52c41a' }} /> 转换完成
            </Divider>
            <FileDownloader
              downloadUrl={result.downloadUrl}
              filename={result.filename}
            />
          </>
        )}
      </Card>
    </div>
  );
}

export default App;
