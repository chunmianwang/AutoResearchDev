import { useState, useEffect } from 'react'
import { Card, Table, Tag, Button, Spin } from 'antd'
import axios from 'axios'

interface TableInfo {
  name: string
  source: string
  database: string
  description: string
  record_count: number
  fields: { name: string; type: string }[]
  created_by: string
  created_at: string
}

const DataCatalog: React.FC = () => {
  const [tables, setTables] = useState<TableInfo[]>([])
  const [loading, setLoading] = useState(false)

  const fetchCatalog = async () => {
    setLoading(true)
    try {
      const res = await axios.get('/api/catalog')
      setTables(res.data.tables || [])
    } catch (error) {
      console.error(error)
    }
    setLoading(false)
  }

  useEffect(() => {
    fetchCatalog()
  }, [])

  const columns = [
    {
      title: '表名',
      dataIndex: 'name',
      key: 'name',
      width: 200
    },
    {
      title: '数据源',
      dataIndex: 'source',
      key: 'source',
      render: (source: string) => <Tag>{source}</Tag>
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description'
    },
    {
      title: '记录数',
      dataIndex: 'record_count',
      key: 'record_count',
      width: 100
    },
    {
      title: '字段数',
      key: 'field_count',
      width: 100,
      render: (_: any, record: TableInfo) => record.fields?.length || 0
    },
    {
      title: '创建者',
      dataIndex: 'created_by',
      key: 'created_by',
      width: 120
    }
  ]

  return (
    <div>
      <Card
        title="数据目录"
        extra={
          <Button onClick={fetchCatalog}>刷新</Button>
        }
      >
        <Spin spinning={loading}>
          <Table
            columns={columns}
            dataSource={tables}
            rowKey="name"
            expandable={{
              expandedRowRender: (record) => (
                <div style={{ padding: '8px 0' }}>
                  <h4>字段详情:</h4>
                  <div style={{ marginTop: 8 }}>
                    {record.fields?.map((f: any) => (
                      <Tag key={f.name} style={{ margin: '4px' }}>
                        {f.name} ({f.type})
                      </Tag>
                    ))}
                  </div>
                  {record.description && (
                    <p style={{ marginTop: 12, color: '#666' }}>{record.description}</p>
                  )}
                </div>
              )
            }}
          />
        </Spin>
      </Card>
    </div>
  )
}

export default DataCatalog