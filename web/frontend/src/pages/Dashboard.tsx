import { useState, useEffect } from 'react'
import { Card, Row, Col, Statistic, Tag, Spin, Descriptions } from 'antd'
import { useParams } from 'react-router-dom'
import axios from 'axios'

interface ProjectDetail {
  project_id: string
  project_name: string
  status: string
  created_at: string
  tables?: string[]
  scripts?: string[]
  analysis?: any
}

const Dashboard: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const [project, setProject] = useState<ProjectDetail | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (id) {
      axios.get(`/api/projects/${id}`)
        .then(res => setProject(res.data))
        .catch(() => setProject(null))
        .finally(() => setLoading(false))
    }
  }, [id])

  if (loading) {
    return <div style={{ textAlign: 'center', padding: 50 }}><Spin size="large" /></div>
  }

  if (!project) {
    return <Card>项目不存在</Card>
  }

  return (
    <div>
      <Card title={`项目: ${project.project_name}`} style={{ marginBottom: 16 }}>
        <Row gutter={16}>
          <Col span={8}>
            <Card>
              <Statistic title="分析表数" value={project.tables?.length || 0} />
            </Card>
          </Col>
          <Col span={8}>
            <Card>
              <Statistic title="生成脚本" value={project.scripts?.length || 0} />
            </Card>
          </Col>
          <Col span={8}>
            <Card>
              <Statistic
                title="状态"
                value={project.status === 'completed' ? '已完成' : project.status === 'failed' ? '失败' : '处理中'}
                valueStyle={{ color: project.status === 'completed' ? '#3f8600' : project.status === 'failed' ? '#cf1322' : '#1890ff' }}
              />
            </Card>
          </Col>
        </Row>
      </Card>

      <Card title="项目信息" style={{ marginBottom: 16 }}>
        <Descriptions column={2}>
          <Descriptions.Item label="项目ID">{project.project_id}</Descriptions.Item>
          <Descriptions.Item label="创建时间">{project.created_at}</Descriptions.Item>
          <Descriptions.Item label="状态">
            <Tag color={project.status === 'completed' ? 'green' : project.status === 'failed' ? 'red' : 'blue'}>
              {project.status}
            </Tag>
          </Descriptions.Item>
        </Descriptions>
      </Card>

      {project.analysis && (
        <Card title="分析结果">
          <pre style={{ background: '#f5f5f5', padding: 16, overflow: 'auto' }}>
            {JSON.stringify(project.analysis, null, 2)}
          </pre>
        </Card>
      )}
    </div>
  )
}

export default Dashboard