import { useState, useEffect } from 'react'
import { Card, Table, Button, Tag, Space, Modal, Form, Input, message } from 'antd'
import { Link } from 'react-router-dom'
import axios from 'axios'

interface Project {
  project_id: string
  project_name: string
  status: string
  created_at: string
}

const Projects: React.FC = () => {
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [form] = Form.useForm()

  const fetchProjects = async () => {
    setLoading(true)
    try {
      const res = await axios.get('/api/projects')
      setProjects(res.data || [])
    } catch (error) {
      console.error(error)
    }
    setLoading(false)
  }

  useEffect(() => {
    fetchProjects()
  }, [])

  const handleCreate = async (values: { requirement: string }) => {
    try {
      await axios.post('/api/requirements', { text: values.requirement })
      message.success('需求已提交')
      setModalVisible(false)
      form.resetFields()
      fetchProjects()
    } catch (error) {
      message.error('提交失败')
    }
  }

  const columns = [
    {
      title: '项目ID',
      dataIndex: 'project_id',
      key: 'project_id',
      width: 120
    },
    {
      title: '项目名',
      dataIndex: 'project_name',
      key: 'project_name'
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const color = status === 'completed' ? 'green' : status === 'failed' ? 'red' : 'blue'
        const text = status === 'completed' ? '已完成' : status === 'failed' ? '失败' : '处理中'
        return <Tag color={color}>{text}</Tag>
      }
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 180
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: Project) => (
        <Space>
          <Link to={`/projects/${record.project_id}`}>
            <Button type="link" size="small">查看</Button>
          </Link>
        </Space>
      )
    }
  ]

  return (
    <div>
      <Card
        title="项目列表"
        extra={
          <Button type="primary" onClick={() => setModalVisible(true)}>
            新建需求
          </Button>
        }
      >
        <Table
          columns={columns}
          dataSource={projects}
          rowKey="project_id"
          loading={loading}
        />
      </Card>

      <Modal
        title="提交新需求"
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        onOk={() => form.submit()}
      >
        <Form form={form} onFinish={handleCreate}>
          <Form.Item
            name="requirement"
            label="需求描述"
            rules={[{ required: true, message: '请输入需求描述' }]}
          >
            <Input.TextArea
              rows={4}
              placeholder="请描述你的需求，例如：分析用户登录行为，生成相关统计报表"
            />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default Projects